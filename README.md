# SkillBridge

**Bridge Skills. Build Careers.**

A full-stack portal for Academia–Industry Collaboration for Skill Mapping, Internships, and Placement — built for **Smart India Hackathon problem statement SIH26044**.

---

## 1. Problem alignment (SIH26044)

> "Portal for Academia–Industry Collaboration for Skill Mapping, Internships and Placement."

SkillBridge closes the loop between what students learn, what industry actually needs, and what institutions can see:

- **Students** get an explainable skill-gap analysis against real job/internship requirements, verified assessments, and a transparent application pipeline.
- **Industry** gets candidates ranked by an explainable match score, privacy-respecting profile access, and a structured feedback loop.
- **Faculty / placement cells** get anonymized, department-level skill-demand and readiness analytics to inform curriculum decisions.

## 2. Core features

- Role-based portal for **student / company / admin / faculty**
- Student skill profiles with self-declared, project-based, certificate-based, and **assessment-verified** skills
- Company-defined opportunities with per-skill required level, importance weight, and mandatory flag
- **Explainable, rule-based skill matching engine** (no black-box ML) with eligibility flags (CGPA, department)
- **Rule-based recommendation engine** for skill gaps and low assessment scores
- **Student privacy & consent module** — three visibility modes plus granular per-field consent toggles
- **Skill assessment module** — Python & SQL Fundamentals (10 MCQs each), auto-scored, feeds back into verified skill levels
- **Industry feedback loop** — structured post-interview / post-internship feedback with visibility control
- Admin company verification, skill management, assessment management, and reporting
- Faculty read-only, anonymized analytics — never exposes individual student data or personal feedback

## 3. Privacy & consent model

Students choose one of three visibility modes on `Privacy Settings`:

| Mode | Behavior |
|---|---|
| `public_to_verified_companies` | Verified companies can discover the profile subject to consent toggles, even before an application. |
| `visible_after_application_only` (default) | Companies see the detailed profile only after the student applies to one of their opportunities. |
| `private` | Companies cannot browse the student at all. After the student applies, only the fields they've consented to share are visible to that company. |

Granular toggles further control resume visibility, academic detail visibility (CGPA/department/year), and direct contact. All API responses that expose student data to a company are filtered server-side through `app/services/privacy.py` — the frontend never has to enforce this on its own.

## 4. Assessment module

- Two seeded assessments: **Python Fundamentals** and **SQL Fundamentals**, each with 10 MCQs.
- Correct answers are never sent to the client before submission.
- On submission: score is calculated, the highest-ever score for that assessment is used to (a) mark the related `StudentSkill` as verified when ≥60%, and (b) raise proficiency level if the assessment-implied level is higher than the student's current one — it never lowers a student's self-declared level.
- Scores below 60% automatically generate a high-priority recommendation.

## 5. Industry feedback loop

Companies can submit structured feedback (5 rating dimensions, strengths, improvement areas, recommended skills, free-text comments) once an application reaches `interview`, `selected`, or `internship_completed` status. Students see feedback only when the company marks it visible. Faculty and admin see aggregated, anonymized analytics only — never raw comments tied to a specific student.

## 5b. AI Career Assistant (chatbox)

Students get a floating chat assistant on every page (`ChatWidget.jsx`). Each message is sent to `POST /api/v1/students/me/chat`, where the backend (`services/ai_chat.py`) grounds the reply in the student's real data: skills, top skill gaps across open roles, open recommendations and recent applications. It calls the Anthropic Claude API, keeps the last 10 turns for continuity, and stores history per student (`GET`/`DELETE /api/v1/students/me/chat/history`).

Set these on the backend (Render env vars or `backend/.env`):

```
ANTHROPIC_API_KEY=your_key_from_console.anthropic.com
ANTHROPIC_MODEL=claude-sonnet-5
```

Without a key the app still runs and the chat replies that the assistant isn't configured. The key stays on the server and is never sent to the frontend.

## 5c. Name and password validation and hashing

- **Name**: 2-100 characters, letters (any language), spaces, `.`, `'`, `-` only. Validated live in the browser and again on the server.
- **Password**: 8+ characters with upper, lower, number and special character, and it must not contain the user's name or email username. The register form shows a live strength meter and checklist.
- **Hashing**: the password is first HMAC-SHA256'd with a server-side pepper (derived from `SECRET_KEY`), then hashed with salted bcrypt. A leaked database alone cannot be brute-forced, and bcrypt's 72-byte limit no longer truncates long passwords. Older plain-bcrypt hashes still verify. Keep `SECRET_KEY` stable: changing it invalidates existing passwords.

## 6. Architecture overview

- **Frontend**: React 18 + Vite + Tailwind CSS, React Router, Axios, React Hook Form, Recharts, Lucide icons, React Hot Toast.
- **Backend**: FastAPI + SQLAlchemy ORM + Pydantic, JWT auth (python-jose) + bcrypt (passlib), PostgreSQL in production (SQLite-compatible for local quick tests).
- **Matching engine**: `backend/app/services/matching.py` — a fully transparent weighted scoring formula (see below), no ML.
- **Recommendation engine**: `backend/app/services/recommendations.py` — rule-based, triggered by match results and low assessment scores.
- **Privacy engine**: `backend/app/services/privacy.py` — centralizes all company-facing student data filtering.

### Matching formula

```
matched_level = min(student_level, required_level)
weighted_matched_score += matched_level * importance_weight
weighted_required_score += required_level * importance_weight
base_match_score = (weighted_matched_score / weighted_required_score) * 100
final_score = clamp(base_match_score - 10% * fully_missing_mandatory_skill_count, 0, 100)
```

Categories: Strong match ≥75%, Moderate match 50–74%, Low match <50%. CGPA and department eligibility are reported as a separate, informational flag alongside the score.

## 7. Repository structure

```
sih-skillbridge-portal/
├── README.md
├── .gitignore
├── render.yaml
├── backend/
│   ├── main.py, seed.py, requirements.txt, runtime.txt, .env.example
│   └── app/
│       ├── core/        # config, database, security, dependencies (auth/RBAC)
│       ├── models/      # SQLAlchemy models
│       ├── schemas/     # Pydantic request/response schemas
│       ├── routers/     # auth, students, companies, opportunities, applications,
│       │                # skills, assessments, feedback, admin, faculty
│       ├── services/    # matching.py, recommendations.py, analytics.py, privacy.py
│       └── utils/       # constants, seed data
└── frontend/
    ├── package.json, vite.config.js, vercel.json, .env.example
    └── src/
        ├── api/axios.js, context/AuthContext.jsx
        ├── components/  # Navbar, Sidebar, route guards, shared UI
        ├── pages/        # public, student/, company/, admin/, faculty/
        └── utils/
```

## 8. Database model overview

`User` (role: student/company/admin/faculty) → `StudentProfile` / `CompanyProfile` / `FacultyProfile`.
`Skill` ←→ `StudentSkill` (proficiency, source, verification) and `OpportunitySkill` (required level, weight, mandatory).
`Opportunity` belongs to a `CompanyProfile`, has many `OpportunitySkill` and `Application`.
`Application` links a `StudentProfile` and `Opportunity` (unique per pair), has one `IndustryFeedback`.
`Assessment` → `AssessmentQuestion`, and a student's `AssessmentAttempt` → `AssessmentAnswer`.
`Recommendation` and `Project`/`Certificate` belong to a `StudentProfile`.

## 9. API overview

All endpoints are under `/api/v1`. See `/docs` (Swagger UI) once the backend is running for the full interactive reference, including request/response schemas. Major groups: `auth`, `students`, `company`, `opportunities`, `applications`, `skills`, `assessments`, `admin`, `faculty`. Companies can only manage their own opportunities/applicants; students can only edit their own data; faculty endpoints are read-only; admin has full access. Unauthenticated requests get `401`; authenticated-but-unauthorized requests get `403`.

## 10. Local setup

### Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
copy .env.example .env      # Windows: copy, macOS/Linux: cp .env.example .env
# edit .env: set DATABASE_URL (PostgreSQL) and SECRET_KEY
python seed.py
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`, docs at `http://localhost:8000/docs`.

> For a quick local smoke test without PostgreSQL installed, you can temporarily set `DATABASE_URL=sqlite:///./skillbridge.db` in `.env` — the app auto-detects and handles both schemes. Production deployments should use PostgreSQL as specified.

### Frontend

```bash
cd frontend
npm install
cp .env.example .env    # set VITE_API_BASE_URL if different from default
npm run dev
```

The app will be available at `http://localhost:5173`.

## 11. Demo credentials

| Role | Email | Password |
|---|---|---|
| Admin | admin@skillbridge.demo | Admin@123 |
| Student | student@skillbridge.demo | Student@123 |
| Company | company@skillbridge.demo | Company@123 |
| Faculty | faculty@skillbridge.demo | Faculty@123 |
| Student (privacy demo, set to Private) | privatestudent@skillbridge.demo | Student@123 |

## 12. Render deployment (backend)

1. Push this repository to GitHub.
2. Create a PostgreSQL database (Render PostgreSQL, Neon, or Supabase).
3. In Render, create a new **Web Service** from the repo.
   - Root directory: `backend`
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
4. Add environment variables: `DATABASE_URL`, `SECRET_KEY`, `ALGORITHM=HS256`, `ACCESS_TOKEN_EXPIRE_MINUTES=1440`, `FRONTEND_URL` (your Vercel URL), `ENVIRONMENT=production`.
5. Once deployed, run the seed script via the Render Shell: `python seed.py`.
6. Confirm `https://<your-backend>.onrender.com/health` returns `{"status":"ok","service":"SkillBridge API"}`.
7. Copy the backend URL for the frontend's `VITE_API_BASE_URL`.

`render.yaml` at the repo root encodes these settings for one-click Render Blueprint deployment (no secrets included — set them in the Render dashboard).

## 13. Vercel deployment (frontend)

1. Import the GitHub repository into Vercel.
2. Root directory: `frontend`
3. Framework preset: Vite
4. Build command: `npm run build`
5. Output directory: `dist`
6. Environment variable: `VITE_API_BASE_URL=https://<your-backend>.onrender.com/api/v1`
7. Deploy, then copy the resulting Vercel URL.

`frontend/vercel.json` rewrites all routes to `/index.html` so React Router refreshes don't 404.

## 14. Production connection checklist

- [ ] Set Render's `FRONTEND_URL` to your Vercel URL, then redeploy the backend (CORS depends on it).
- [ ] Confirm the deployed frontend can call `GET /api/v1/health` successfully.
- [ ] Test: register/login, skill matching on an opportunity, taking an assessment, privacy restriction on a company's candidate view, applying to a job, submitting company feedback, and faculty analytics.

## 15. Troubleshooting

| Symptom | Likely cause / fix |
|---|---|
| CORS error in browser console | `FRONTEND_URL` on the backend doesn't match your frontend's actual origin — update and redeploy. |
| Render backend fails to start | Check the build log for missing dependencies; confirm the start command and root directory (`backend`) are correct. |
| Frontend calls fail / wrong host | Check `VITE_API_BASE_URL` includes `/api/v1` and matches your backend's deployed URL exactly. |
| `DATABASE_URL` errors | Ensure the URL scheme is `postgresql://` or `postgres://` (both handled) and credentials/host are correct. |
| React Router 404 on page refresh (Vercel) | Confirm `vercel.json` rewrites are present and the build output directory is `dist`. |
| Missing environment variables | Copy `.env.example` to `.env` in both `backend/` and `frontend/` and fill in real values before running. |

## 16. Manual testing checklist

- [ ] Register as a student, company, and faculty account
- [ ] Student: complete profile, add skills, set privacy mode to each of the 3 options
- [ ] Student: browse opportunities, view match score & eligibility breakdown, apply
- [ ] Student: take the Python or SQL assessment, confirm score updates verified skill level
- [ ] Student: view recommendations generated from skill gaps / low assessment score
- [ ] Company: create an opportunity with required skills, view applicants ranked by match score
- [ ] Company: view a candidate's privacy-filtered profile, submit feedback after interview
- [ ] Admin: verify a company, add a skill, create an assessment, view reports
- [ ] Faculty: view anonymized dashboard, skill trends, and feedback analytics (no student names)
