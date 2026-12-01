import { Routes, Route } from 'react-router-dom'

import LandingPage from './pages/LandingPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForgotPasswordPage from './pages/ForgotPasswordPage'
import NotFoundPage from './pages/NotFoundPage'

import AppLayout from './components/AppLayout'
import ProtectedRoute from './components/ProtectedRoute'
import RoleRoute from './components/RoleRoute'

// Student pages
import StudentDashboard from './pages/student/StudentDashboard'
import StudentProfile from './pages/student/StudentProfile'
import StudentSkills from './pages/student/StudentSkills'
import PrivacySettings from './pages/student/PrivacySettings'
import SkillGapPage from './pages/student/SkillGapPage'
import OpportunitiesPage from './pages/student/OpportunitiesPage'
import OpportunityDetails from './pages/student/OpportunityDetails'
import MyApplications from './pages/student/MyApplications'
import RecommendationsPage from './pages/student/RecommendationsPage'
import AssessmentsPage from './pages/student/AssessmentsPage'
import TakeAssessment from './pages/student/TakeAssessment'
import IndustryFeedbackPage from './pages/student/IndustryFeedbackPage'
import PersonalizedRoadmapPage from './pages/student/PersonalizedRoadmapPage'

// Company pages
import CompanyDashboard from './pages/company/CompanyDashboard'
import CompanyProfile from './pages/company/CompanyProfile'
import CreateOpportunity from './pages/company/CreateOpportunity'
import ManageOpportunities from './pages/company/ManageOpportunities'
import ApplicantsPage from './pages/company/ApplicantsPage'

// Admin pages
import AdminDashboard from './pages/admin/AdminDashboard'
import ManageCompanies from './pages/admin/ManageCompanies'
import ManageSkills from './pages/admin/ManageSkills'
import ManageAssessments from './pages/admin/ManageAssessments'
import ReportsPage from './pages/admin/ReportsPage'

// Faculty pages
import FacultyDashboard from './pages/faculty/FacultyDashboard'
import SkillTrendsPage from './pages/faculty/SkillTrendsPage'
import IndustryFeedbackAnalytics from './pages/faculty/IndustryFeedbackAnalytics'

export default function App() {
  return (
    <Routes>
      {/* Public pages */}
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />
      <Route
        path="/forgot-password"
        element={<ForgotPasswordPage />}
      />

      {/* Protected pages */}
      <Route element={<ProtectedRoute />}>
        <Route element={<AppLayout />}>

          {/* Student */}
          <Route element={<RoleRoute allowed={['student']} />}>
            <Route
              path="/student/dashboard"
              element={<StudentDashboard />}
            />

            <Route
              path="/student/profile"
              element={<StudentProfile />}
            />

            <Route
              path="/student/skills"
              element={<StudentSkills />}
            />

            <Route
              path="/student/privacy"
              element={<PrivacySettings />}
            />

            <Route
              path="/student/skill-gap"
              element={<SkillGapPage />}
            />

            <Route
              path="/student/roadmap"
              element={<PersonalizedRoadmapPage />}
            />

            <Route
              path="/student/opportunities"
              element={<OpportunitiesPage />}
            />

            <Route
              path="/student/opportunities/:id"
              element={<OpportunityDetails />}
            />

            <Route
              path="/student/applications"
              element={<MyApplications />}
            />

            <Route
              path="/student/recommendations"
              element={<RecommendationsPage />}
            />

            <Route
              path="/student/assessments"
              element={<AssessmentsPage />}
            />

            <Route
              path="/student/assessments/:assessmentId/take"
              element={<TakeAssessment />}
            />

            <Route
              path="/student/feedback"
              element={<IndustryFeedbackPage />}
            />
          </Route>

          {/* Company */}
          <Route element={<RoleRoute allowed={['company']} />}>
            <Route
              path="/company/dashboard"
              element={<CompanyDashboard />}
            />

            <Route
              path="/company/profile"
              element={<CompanyProfile />}
            />

            <Route
              path="/company/opportunities/new"
              element={<CreateOpportunity />}
            />

            <Route
              path="/company/opportunities"
              element={<ManageOpportunities />}
            />

            <Route
              path="/company/opportunities/:opportunityId/applicants"
              element={<ApplicantsPage />}
            />

            <Route
              path="/company/applicants"
              element={<ApplicantsPage />}
            />
          </Route>

          {/* Admin */}
          <Route element={<RoleRoute allowed={['admin']} />}>
            <Route
              path="/admin/dashboard"
              element={<AdminDashboard />}
            />

            <Route
              path="/admin/companies"
              element={<ManageCompanies />}
            />

            <Route
              path="/admin/skills"
              element={<ManageSkills />}
            />

            <Route
              path="/admin/assessments"
              element={<ManageAssessments />}
            />

            <Route
              path="/admin/reports"
              element={<ReportsPage />}
            />
          </Route>

          {/* Faculty */}
          <Route element={<RoleRoute allowed={['faculty']} />}>
            <Route
              path="/faculty/dashboard"
              element={<FacultyDashboard />}
            />

            <Route
              path="/faculty/skill-trends"
              element={<SkillTrendsPage />}
            />

            <Route
              path="/faculty/feedback-analytics"
              element={<IndustryFeedbackAnalytics />}
            />
          </Route>

        </Route>
      </Route>

      {/* Unknown routes */}
      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}