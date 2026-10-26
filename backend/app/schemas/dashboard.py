from typing import Optional, List, Dict, Any
from pydantic import BaseModel


class ChartDataPoint(BaseModel):
    label: str
    value: float


class StudentDashboardResponse(BaseModel):
    full_name: str
    profile_completion_percentage: int
    total_skills: int
    verified_skills: int
    profile_visibility: str
    application_status_summary: Dict[str, int]
    top_skill_gaps: List[str]
    skills_chart: List[ChartDataPoint]
    recommendations_count: int
    assessments_taken: int
    average_assessment_score: Optional[float] = None
    recent_visible_feedback_count: int


class CompanyDashboardResponse(BaseModel):
    company_name: str
    is_verified: bool
    active_opportunities: int
    total_applicants: int
    shortlisted_candidates: int
    selected_candidates: int
    top_required_skills: List[ChartDataPoint]


class AdminDashboardResponse(BaseModel):
    total_students: int
    total_companies: int
    verified_companies: int
    total_opportunities: int
    total_applications: int
    most_demanded_skills: List[ChartDataPoint]
    opportunity_type_breakdown: List[ChartDataPoint]
    application_status_breakdown: List[ChartDataPoint]


class FacultyDashboardResponse(BaseModel):
    department_skill_readiness: List[ChartDataPoint]
    high_demand_skills: List[ChartDataPoint]
    student_skill_gap_summary: List[ChartDataPoint]
    assessment_performance_summary: List[ChartDataPoint]
    average_feedback_ratings: Dict[str, float]
