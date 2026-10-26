from typing import List
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student, require_admin
from app.models.user import User
from app.models.profile import StudentProfile
from app.models.skill import Skill, StudentSkill
from app.models.assessment import Assessment, AssessmentQuestion, AssessmentAttempt, AssessmentAnswer
from app.schemas.assessment import (
    AssessmentResponse, AssessmentDetailResponse, StartAttemptResponse, SubmitAttemptRequest,
    AttemptResultResponse, AttemptHistoryResponse, AssessmentCreateAdmin, QuestionForAttempt,
)
from app.services import recommendations

router = APIRouter(tags=["Assessments"])


def _proficiency_from_score(score: float) -> int:
    if score >= 90:
        return 5
    if score >= 75:
        return 4
    if score >= 60:
        return 3
    if score >= 40:
        return 2
    return 1


@router.get("/api/v1/assessments", response_model=List[AssessmentResponse])
def list_assessments(db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    assessments = db.query(Assessment).filter(Assessment.is_active == True).all()  # noqa: E712
    results = []
    for a in assessments:
        best_score = None
        if profile:
            attempts = db.query(AssessmentAttempt).filter(
                AssessmentAttempt.assessment_id == a.id, AssessmentAttempt.student_id == profile.id,
                AssessmentAttempt.status == "submitted",
            ).all()
            if attempts:
                best_score = max(x.score_percentage or 0 for x in attempts)
        item = AssessmentResponse.model_validate(a)
        item.skill_name = a.skill.name if a.skill else None
        item.total_questions = len(a.questions)
        item.best_score = best_score
        results.append(item)
    return results


@router.get("/api/v1/assessments/{assessment_id}", response_model=AssessmentResponse)
def get_assessment(assessment_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    item = AssessmentResponse.model_validate(a)
    item.skill_name = a.skill.name if a.skill else None
    item.total_questions = len(a.questions)
    return item


@router.post("/api/v1/assessments/{assessment_id}/start", response_model=StartAttemptResponse)
def start_assessment(assessment_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        raise HTTPException(status_code=400, detail="Student profile not found.")
    a = db.query(Assessment).filter(Assessment.id == assessment_id, Assessment.is_active == True).first()  # noqa: E712
    if not a:
        raise HTTPException(status_code=404, detail="Assessment not found.")

    attempt = AssessmentAttempt(
        assessment_id=a.id, student_id=profile.id, total_questions=len(a.questions), status="started"
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    # Never expose correct_option before submission
    questions = [QuestionForAttempt.model_validate(q) for q in a.questions]
    return StartAttemptResponse(
        attempt_id=attempt.id, assessment_id=a.id, questions=questions, started_at=attempt.started_at
    )


@router.post("/api/v1/assessments/attempts/{attempt_id}/submit", response_model=AttemptResultResponse)
def submit_attempt(attempt_id: int, payload: SubmitAttemptRequest, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    attempt = db.query(AssessmentAttempt).filter(AssessmentAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found.")
    if not profile or attempt.student_id != profile.id:
        raise HTTPException(status_code=403, detail="You can only submit your own attempts.")
    if attempt.status == "submitted":
        raise HTTPException(status_code=400, detail="This attempt has already been submitted.")

    questions = {q.id: q for q in attempt.assessment.questions}
    correct_count = 0
    for ans in payload.answers:
        q = questions.get(ans.question_id)
        if not q:
            continue
        is_correct = (ans.selected_option == q.correct_option)
        if is_correct:
            correct_count += 1
        db.add(AssessmentAnswer(
            attempt_id=attempt.id, question_id=ans.question_id,
            selected_option=ans.selected_option, is_correct=is_correct,
        ))

    total = attempt.total_questions or len(questions)
    score_pct = round((correct_count / total) * 100, 2) if total else 0.0

    attempt.correct_answers = correct_count
    attempt.score_percentage = score_pct
    attempt.status = "submitted"
    attempt.submitted_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(attempt)

    # Update StudentSkill with highest completed score for this assessment's skill
    skill_id = attempt.assessment.skill_id
    best_score = db.query(AssessmentAttempt).filter(
        AssessmentAttempt.student_id == profile.id, AssessmentAttempt.assessment_id == attempt.assessment_id,
        AssessmentAttempt.status == "submitted",
    ).all()
    highest = max(a.score_percentage or 0 for a in best_score)

    student_skill = db.query(StudentSkill).filter(
        StudentSkill.student_id == profile.id, StudentSkill.skill_id == skill_id
    ).first()
    suggested_level = _proficiency_from_score(highest)
    is_verified = highest >= 60
    if student_skill:
        student_skill.assessment_score = int(highest)
        student_skill.is_verified = is_verified
        if suggested_level > student_skill.proficiency_level:
            student_skill.proficiency_level = suggested_level
            student_skill.source = "assessment"
    else:
        student_skill = StudentSkill(
            student_id=profile.id, skill_id=skill_id, proficiency_level=suggested_level,
            source="assessment", assessment_score=int(highest), is_verified=is_verified,
        )
        db.add(student_skill)
    db.commit()

    if score_pct < 60:
        recommendations.generate_from_low_assessment(
            db, profile.id, skill_id, attempt.assessment.skill.name if attempt.assessment.skill else "this skill", score_pct
        )

    if score_pct >= 90:
        perf_msg = "Outstanding! You have demonstrated excellent mastery of this skill."
    elif score_pct >= 75:
        perf_msg = "Great job! You have a strong grasp of this skill."
    elif score_pct >= 60:
        perf_msg = "Good work. You have a solid foundational understanding."
    elif score_pct >= 40:
        perf_msg = "You're getting there — some core concepts need more practice."
    else:
        perf_msg = "This skill needs significant improvement before it can be considered verified."

    next_steps = []
    if score_pct < 60:
        next_steps.append("Review the fundamentals and retake this assessment to improve your verified score.")
        next_steps.append("Check your Recommendations page for a suggested learning resource.")
    else:
        next_steps.append("Consider applying to opportunities that value this skill.")
        next_steps.append("Try a related assessment to broaden your verified skill set.")

    return AttemptResultResponse(
        attempt_id=attempt.id, assessment_title=attempt.assessment.title,
        score_percentage=score_pct, correct_answers=correct_count, total_questions=total,
        performance_message=perf_msg, recommended_next_steps=next_steps, submitted_at=attempt.submitted_at,
    )


@router.get("/api/v1/assessments/me/attempts", response_model=List[AttemptHistoryResponse])
def my_attempts(db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    if not profile:
        return []
    attempts = db.query(AssessmentAttempt).filter(AssessmentAttempt.student_id == profile.id).order_by(
        AssessmentAttempt.started_at.desc()
    ).all()
    results = []
    for a in attempts:
        item = AttemptHistoryResponse.model_validate(a)
        item.assessment_title = a.assessment.title if a.assessment else None
        results.append(item)
    return results


@router.get("/api/v1/assessments/me/attempts/{attempt_id}/result", response_model=AttemptResultResponse)
def get_attempt_result(attempt_id: int, db: Session = Depends(get_db), current_user: User = Depends(require_student)):
    profile = db.query(StudentProfile).filter(StudentProfile.user_id == current_user.id).first()
    attempt = db.query(AssessmentAttempt).filter(AssessmentAttempt.id == attempt_id).first()
    if not attempt:
        raise HTTPException(status_code=404, detail="Attempt not found.")
    if not profile or attempt.student_id != profile.id:
        raise HTTPException(status_code=403, detail="You can only view your own results.")
    if attempt.status != "submitted":
        raise HTTPException(status_code=400, detail="This attempt has not been submitted yet.")

    return AttemptResultResponse(
        attempt_id=attempt.id, assessment_title=attempt.assessment.title,
        score_percentage=attempt.score_percentage, correct_answers=attempt.correct_answers,
        total_questions=attempt.total_questions,
        performance_message="See your results below.", recommended_next_steps=[],
        submitted_at=attempt.submitted_at,
    )


# --- Admin management of assessments ---

@router.post("/api/v1/admin/assessments", response_model=AssessmentResponse, status_code=201)
def admin_create_assessment(payload: AssessmentCreateAdmin, db: Session = Depends(get_db), _=Depends(require_admin)):
    skill = db.query(Skill).filter(Skill.id == payload.skill_id).first()
    if not skill:
        raise HTTPException(status_code=404, detail="Skill not found.")
    a = Assessment(
        title=payload.title, skill_id=payload.skill_id, description=payload.description,
        difficulty=payload.difficulty, duration_minutes=payload.duration_minutes,
    )
    db.add(a)
    db.commit()
    db.refresh(a)
    for q in payload.questions:
        db.add(AssessmentQuestion(assessment_id=a.id, **q.model_dump()))
    db.commit()
    db.refresh(a)
    item = AssessmentResponse.model_validate(a)
    item.skill_name = skill.name
    item.total_questions = len(a.questions)
    return item


@router.put("/api/v1/admin/assessments/{assessment_id}", response_model=AssessmentResponse)
def admin_update_assessment(assessment_id: int, payload: AssessmentCreateAdmin, db: Session = Depends(get_db), _=Depends(require_admin)):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    a.title = payload.title
    a.skill_id = payload.skill_id
    a.description = payload.description
    a.difficulty = payload.difficulty
    a.duration_minutes = payload.duration_minutes
    if payload.questions:
        db.query(AssessmentQuestion).filter(AssessmentQuestion.assessment_id == a.id).delete()
        for q in payload.questions:
            db.add(AssessmentQuestion(assessment_id=a.id, **q.model_dump()))
    db.commit()
    db.refresh(a)
    item = AssessmentResponse.model_validate(a)
    item.skill_name = a.skill.name if a.skill else None
    item.total_questions = len(a.questions)
    return item


@router.delete("/api/v1/admin/assessments/{assessment_id}", status_code=204)
def admin_delete_assessment(assessment_id: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    a = db.query(Assessment).filter(Assessment.id == assessment_id).first()
    if not a:
        raise HTTPException(status_code=404, detail="Assessment not found.")
    a.is_active = False
    db.commit()
    return None
