import { useEffect, useMemo, useState } from 'react'
import api from '../../api/axios'
import MLIntelligencePanel from '../../components/MLIntelligencePanel'

function formatNumber(value, digits = 1) {
  const number = Number(value)
  if (Number.isNaN(number)) return '0'
  return number.toFixed(digits)
}

function getTierClass(tier) {
  if (tier === 'High Fit') return 'high'
  if (tier === 'Good Fit') return 'good'
  if (tier === 'Potential Fit') return 'potential'
  return 'low'
}

function getPhaseClass(status) {
  if (status === 'active') return 'active'
  if (status === 'next') return 'next'
  if (status === 'ready') return 'ready'
  if (status === 'in_progress') return 'progress'
  return 'future'
}

function SkillPlan({ bottleneck }) {
  const [open, setOpen] = useState(false)

  const plan = bottleneck.learning_plan || {}

  return (
    <div className="skill-card">
      <div
        className="skill-card-header"
        onClick={() => setOpen(!open)}
      >
        <div className="skill-main">
          <div className="skill-icon">
            {bottleneck.skill?.charAt(0)?.toUpperCase() || '?'}
          </div>

          <div>
            <h3>{bottleneck.skill}</h3>

            <p>
              Affects {bottleneck.opportunities_affected} active
              opportunities
            </p>
          </div>
        </div>

        <div className="skill-right">
          <div className="skill-impact">
            +{formatNumber(bottleneck.estimated_opportunity_impact)} pts*
          </div>

          <span className={`expand-icon ${open ? 'open' : ''}`}>
            +
          </span>
        </div>
      </div>

      {open && (
        <div className="skill-plan">
          <div className="skill-stats">
            <div>
              <span>Current level</span>
              <strong>
                {formatNumber(bottleneck.current_proficiency, 1)}
                /5
              </strong>
            </div>

            <div>
              <span>Gap severity</span>
              <strong>
                {formatNumber(bottleneck.gap_severity, 1)}
              </strong>
            </div>

            <div>
              <span>Recommended</span>
              <strong>
                {plan.recommended_level || 'Beginner'}
              </strong>
            </div>
          </div>

          <div className="why-box">
            <strong>Why this matters</strong>
            <p>{bottleneck.why_it_matters}</p>
          </div>

          {plan.concepts_to_learn?.length > 0 && (
            <div className="plan-section">
              <h4>Learn these concepts</h4>

              <div className="concept-list">
                {plan.concepts_to_learn.map((concept, index) => (
                  <span key={index} className="concept">
                    {concept}
                  </span>
                ))}
              </div>
            </div>
          )}

          {plan.learning_resources?.length > 0 && (
            <div className="plan-section">
              <h4>Learning resources</h4>

              <div className="resource-list">
                {plan.learning_resources.map((resource, index) => (
                  <a
                    key={index}
                    href={resource.url}
                    target="_blank"
                    rel="noreferrer"
                    className="resource-card"
                  >
                    <div className="resource-icon">↗</div>

                    <div>
                      <strong>{resource.title}</strong>
                      <span>{resource.provider}</span>
                    </div>
                  </a>
                ))}
              </div>
            </div>
          )}

          {plan.practice_problems?.length > 0 && (
            <div className="plan-section">
              <h4>
                Personalized practice
                <span className="difficulty-label">
                  {plan.recommended_level}
                </span>
              </h4>

              <div className="practice-list">
                {plan.practice_problems.map((problem, index) => (
                  <a
                    key={index}
                    href={problem.url}
                    target="_blank"
                    rel="noreferrer"
                    className="practice-card"
                  >
                    <div className="problem-number">
                      {problem.id || '•'}
                    </div>

                    <div className="problem-info">
                      <strong>{problem.title}</strong>

                      <span>
                        {problem.platform}
                      </span>
                    </div>

                    <span
                      className={`difficulty ${String(
                        problem.difficulty
                      )
                        .toLowerCase()
                        .replace('/', '-')}`}
                    >
                      {problem.difficulty}
                    </span>
                  </a>
                ))}
              </div>
            </div>
          )}

          {plan.practice_problems?.length === 0 && (
            <div className="no-practice">
              <span>ℹ</span>
              <p>
                No coding problems are mapped to this skill yet.
                Follow the learning resource and complete an
                assessment afterward.
              </p>
            </div>
          )}

          <div className="plan-footer">
            <span>
              Estimated impact: +{formatNumber(
                plan.estimated_opportunity_impact
              )} readiness points*
            </span>

            <span>
              {plan.next_step}
            </span>
          </div>
        </div>
      )}
    </div>
  )
}

function OpportunityCard({ opportunity }) {
  const analysis = opportunity.skill_analysis || {}

  const missing = analysis.missing_skills || []

  return (
    <div className="opportunity-card">
      <div className="opportunity-top">
        <div>
          <span
            className={`tier ${getTierClass(
              opportunity.match_tier
            )}`}
          >
            {opportunity.match_tier}
          </span>

          <h3>{opportunity.title}</h3>

          <p className="opportunity-meta">
            {opportunity.opportunity_type || 'Opportunity'}
            {opportunity.location
              ? ` • ${opportunity.location}`
              : ''}
            {opportunity.work_mode
              ? ` • ${opportunity.work_mode}`
              : ''}
          </p>
        </div>

        <div className="match-score">
          <strong>
            {formatNumber(opportunity.match_score)}%
          </strong>
          <span>match</span>
        </div>
      </div>

      <div className="match-bars">
        <div>
          <div className="bar-label">
            <span>Skill coverage</span>
            <strong>
              {formatNumber(
                analysis.skill_coverage
              )}%
            </strong>
          </div>

          <div className="bar">
            <div
              style={{
                width: `${Math.min(
                  100,
                  Math.max(
                    0,
                    Number(
                      analysis.skill_coverage || 0
                    )
                  )
                )}%`
              }}
            />
          </div>
        </div>

        <div>
          <div className="bar-label">
            <span>Mandatory skills</span>
            <strong>
              {formatNumber(
                analysis.mandatory_coverage
              )}%
            </strong>
          </div>

          <div className="bar">
            <div
              style={{
                width: `${Math.min(
                  100,
                  Math.max(
                    0,
                    Number(
                      analysis.mandatory_coverage || 0
                    )
                  )
                )}%`
              }}
            />
          </div>
        </div>
      </div>

      {missing.length > 0 && (
        <div className="missing-skills">
          <span>Missing / improve:</span>

          <div>
            {missing.slice(0, 5).map((item, index) => (
              <span key={index}>
                {typeof item === 'string'
                  ? item
                  : item.skill}
              </span>
            ))}
          </div>
        </div>
      )}

      <div className="opportunity-footer">
        <span>
          {analysis.matched_skill_count || 0}/
          {analysis.required_skill_count || 0} skills matched
        </span>

        <button type="button">
          View opportunity →
        </button>
      </div>
    </div>
  )
}

export default function StudentDashboard() {
  const [mission, setMission] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [activeTab, setActiveTab] = useState('mission')
  const [showAllOpportunities, setShowAllOpportunities] =
    useState(false)

  async function loadMission() {
    try {
      setLoading(true)
      setError('')

      const response = await api.get(
        '/students/me/career-mission?mode=demo'
      )

      setMission(response.data)
    } catch (err) {
      console.error(err)

      setError(
        err?.response?.data?.detail ||
          'Unable to load your Career Mission.'
      )
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadMission()
  }, [])

  const readiness = Number(
    mission?.career_mission?.readiness_score || 0
  )

  const readinessAngle = Math.min(
    100,
    Math.max(0, readiness)
  )

  const readinessStyle = {
    background: `conic-gradient(
      currentColor ${readinessAngle * 3.6}deg,
      rgba(255,255,255,0.08) ${readinessAngle * 3.6}deg
    )`
  }

  const bottlenecks = mission?.bottlenecks || []

  const roadmap = mission?.roadmap || []

  const allOpportunities =
    mission?.opportunity_landscape?.all_opportunities ||
    []

  const visibleOpportunities = showAllOpportunities
    ? allOpportunities
    : allOpportunities.slice(0, 6)

  const snapshot = mission?.student_snapshot || {}

  const highFitCount =
    mission?.opportunity_landscape?.high_fit?.count || 0

  const goodFitCount =
    mission?.opportunity_landscape?.good_fit?.count || 0

  const totalOpportunities =
    mission?.opportunity_landscape?.total || 0

  const topBottleneck = bottlenecks[0]

  const missionTitle =
    mission?.career_mission?.target_career ||
    'Your Career Mission'

  const readinessLabel =
    mission?.career_mission?.readiness_label ||
    'Building Stage'

  const nextAction =
    mission?.next_best_action

  const opportunityCategories = useMemo(() => {
    return {
      high: mission?.opportunity_landscape?.high_fit
        ?.opportunities || [],

      good: mission?.opportunity_landscape?.good_fit
        ?.opportunities || [],

      potential:
        mission?.opportunity_landscape?.potential_fit
          ?.opportunities || []
    }
  }, [mission])

  if (loading) {
    return (
      <div className="career-page">
        <div className="loading-screen">
          <div className="loading-orb" />
          <h2>Building your Career Mission...</h2>
          <p>
            Analyzing your skills, opportunities and
            next-best actions.
          </p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="career-page">
        <div className="error-screen">
          <div className="error-icon">!</div>
          <h2>Career Mission unavailable</h2>
          <p>{error}</p>

          <button
            className="primary-button"
            onClick={loadMission}
          >
            Try again
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="career-page">
      <style>{`
        * {
          box-sizing: border-box;
        }

        .career-page {
          min-height: 100vh;
          padding: 28px;
          background:
            radial-gradient(
              circle at 10% 0%,
              rgba(99,102,241,0.15),
              transparent 28%
            ),
            radial-gradient(
              circle at 90% 10%,
              rgba(14,165,233,0.12),
              transparent 28%
            ),
            #080b14;
          color: #f8fafc;
          font-family:
            Inter,
            ui-sans-serif,
            system-ui,
            -apple-system,
            BlinkMacSystemFont,
            "Segoe UI",
            sans-serif;
        }

        .career-container {
          max-width: 1420px;
          margin: 0 auto;
        }

        .loading-screen,
        .error-screen {
          min-height: 70vh;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-direction: column;
          text-align: center;
          gap: 10px;
        }

        .loading-orb {
          width: 60px;
          height: 60px;
          border-radius: 50%;
          border: 3px solid rgba(255,255,255,0.08);
          border-top-color: #818cf8;
          animation: spin 1s linear infinite;
          margin-bottom: 15px;
        }

        @keyframes spin {
          to {
            transform: rotate(360deg);
          }
        }

        .error-icon {
          width: 54px;
          height: 54px;
          border-radius: 50%;
          display: grid;
          place-items: center;
          background: rgba(239,68,68,0.15);
          color: #f87171;
          font-size: 26px;
          font-weight: 800;
        }

        .error-screen p {
          color: #94a3b8;
          max-width: 500px;
        }

        .top-nav {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 24px;
        }

        .brand {
          display: flex;
          align-items: center;
          gap: 12px;
        }

        .brand-mark {
          width: 42px;
          height: 42px;
          border-radius: 13px;
          display: grid;
          place-items: center;
          background:
            linear-gradient(
              135deg,
              #6366f1,
              #06b6d4
            );
          font-weight: 900;
          font-size: 18px;
        }

        .brand h2 {
          margin: 0;
          font-size: 18px;
        }

        .brand span {
          color: #64748b;
          font-size: 12px;
        }

        .demo-badge {
          padding: 8px 12px;
          border-radius: 999px;
          font-size: 11px;
          font-weight: 700;
          background: rgba(245,158,11,0.12);
          border: 1px solid rgba(245,158,11,0.25);
          color: #fbbf24;
        }

        .hero {
          position: relative;
          overflow: hidden;
          border-radius: 28px;
          padding: 34px;
          background:
            linear-gradient(
              135deg,
              rgba(99,102,241,0.18),
              rgba(15,23,42,0.9)
            );
          border: 1px solid rgba(148,163,184,0.12);
          box-shadow:
            0 30px 80px rgba(0,0,0,0.25);
        }

        .hero::after {
          content: "";
          position: absolute;
          width: 300px;
          height: 300px;
          right: -100px;
          top: -120px;
          border-radius: 50%;
          background: rgba(56,189,248,0.08);
          filter: blur(20px);
        }

        .hero-grid {
          position: relative;
          z-index: 1;
          display: grid;
          grid-template-columns: 1fr auto;
          gap: 40px;
          align-items: center;
        }

        .eyebrow {
          color: #818cf8;
          text-transform: uppercase;
          letter-spacing: 0.15em;
          font-size: 11px;
          font-weight: 800;
          margin-bottom: 10px;
        }

        .hero h1 {
          margin: 0;
          font-size: clamp(30px, 4vw, 52px);
          line-height: 1.05;
          letter-spacing: -0.04em;
        }

        .hero-subtitle {
          color: #94a3b8;
          max-width: 700px;
          line-height: 1.7;
          margin: 18px 0 0;
        }

        .mission-line {
          margin-top: 20px;
          display: inline-flex;
          align-items: center;
          gap: 9px;
          padding: 10px 14px;
          border-radius: 12px;
          background: rgba(15,23,42,0.65);
          border: 1px solid rgba(148,163,184,0.12);
          color: #cbd5e1;
          font-size: 13px;
        }

        .mission-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
          background: #22c55e;
          box-shadow: 0 0 15px rgba(34,197,94,0.7);
        }

        .readiness-wrap {
          display: flex;
          justify-content: center;
        }

        .readiness-circle {
          width: 190px;
          height: 190px;
          border-radius: 50%;
          display: grid;
          place-items: center;
          color: #818cf8;
          position: relative;
        }

        .readiness-circle::before {
          content: "";
          position: absolute;
          inset: 10px;
          background: #0d111c;
          border-radius: 50%;
        }

        .readiness-content {
          position: relative;
          z-index: 2;
          text-align: center;
        }

        .readiness-number {
          font-size: 44px;
          font-weight: 900;
          letter-spacing: -0.05em;
        }

        .readiness-percent {
          font-size: 18px;
        }

        .readiness-label {
          display: block;
          color: #94a3b8;
          font-size: 11px;
          margin-top: 3px;
        }

        .stat-grid {
          display: grid;
          grid-template-columns: repeat(4, 1fr);
          gap: 14px;
          margin-top: 18px;
        }

        .stat {
          padding: 18px;
          border-radius: 17px;
          background: rgba(15,23,42,0.75);
          border: 1px solid rgba(148,163,184,0.09);
        }

        .stat span {
          color: #64748b;
          font-size: 11px;
          text-transform: uppercase;
          letter-spacing: 0.08em;
        }

        .stat strong {
          display: block;
          font-size: 25px;
          margin-top: 7px;
        }

        .stat small {
          display: block;
          color: #64748b;
          margin-top: 3px;
        }

        .warning {
          margin-top: 18px;
          padding: 14px 16px;
          border-radius: 15px;
          display: flex;
          gap: 12px;
          align-items: flex-start;
          background: rgba(245,158,11,0.08);
          border: 1px solid rgba(245,158,11,0.18);
          color: #fcd34d;
          font-size: 12px;
          line-height: 1.6;
        }

        .warning strong {
          color: #fbbf24;
        }

        .dashboard-grid {
          display: grid;
          grid-template-columns: 1fr 360px;
          gap: 20px;
          margin-top: 20px;
        }

        .panel {
          background: rgba(15,23,42,0.76);
          border: 1px solid rgba(148,163,184,0.09);
          border-radius: 22px;
          padding: 23px;
        }

        .panel-title {
          display: flex;
          justify-content: space-between;
          gap: 15px;
          align-items: flex-start;
          margin-bottom: 20px;
        }

        .panel-title h2 {
          margin: 0;
          font-size: 20px;
        }

        .panel-title p {
          color: #64748b;
          font-size: 12px;
          margin: 6px 0 0;
        }

        .next-action {
          padding: 22px;
          border-radius: 18px;
          background:
            linear-gradient(
              135deg,
              rgba(99,102,241,0.16),
              rgba(6,182,212,0.06)
            );
          border: 1px solid rgba(99,102,241,0.18);
        }

        .action-label {
          font-size: 10px;
          color: #818cf8;
          font-weight: 800;
          text-transform: uppercase;
          letter-spacing: 0.12em;
        }

        .next-action h3 {
          margin: 9px 0;
          font-size: 20px;
        }

        .next-action p {
          color: #94a3b8;
          line-height: 1.6;
          font-size: 13px;
        }

        .action-button {
          border: 0;
          padding: 11px 15px;
          border-radius: 10px;
          cursor: pointer;
          background: #6366f1;
          color: white;
          font-weight: 700;
          margin-top: 7px;
        }

        .position-grid {
          display: grid;
          grid-template-columns: repeat(2, 1fr);
          gap: 10px;
        }

        .position-item {
          padding: 14px;
          background: rgba(2,6,23,0.45);
          border-radius: 13px;
        }

        .position-item span {
          display: block;
          color: #64748b;
          font-size: 11px;
        }

        .position-item strong {
          display: block;
          margin-top: 5px;
          font-size: 18px;
        }

        .tabs {
          display: flex;
          gap: 8px;
          padding: 5px;
          background: rgba(2,6,23,0.45);
          border-radius: 13px;
          margin-bottom: 20px;
        }

        .tab {
          flex: 1;
          border: 0;
          background: transparent;
          color: #64748b;
          padding: 10px;
          border-radius: 9px;
          cursor: pointer;
          font-weight: 700;
          font-size: 12px;
        }

        .tab.active {
          color: white;
          background: #1e293b;
        }

        .bottleneck-list {
          display: grid;
          gap: 10px;
        }

        .skill-card {
          border: 1px solid rgba(148,163,184,0.09);
          border-radius: 16px;
          overflow: hidden;
          background: rgba(2,6,23,0.28);
        }

        .skill-card-header {
          padding: 17px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          cursor: pointer;
        }

        .skill-main {
          display: flex;
          gap: 13px;
          align-items: center;
        }

        .skill-icon {
          width: 40px;
          height: 40px;
          border-radius: 12px;
          display: grid;
          place-items: center;
          background: rgba(99,102,241,0.15);
          color: #a5b4fc;
          font-weight: 900;
        }

        .skill-main h3 {
          margin: 0;
          font-size: 15px;
        }

        .skill-main p {
          margin: 4px 0 0;
          color: #64748b;
          font-size: 11px;
        }

        .skill-right {
          display: flex;
          gap: 14px;
          align-items: center;
        }

        .skill-impact {
          color: #34d399;
          font-size: 11px;
          font-weight: 800;
        }

        .expand-icon {
          width: 27px;
          height: 27px;
          border-radius: 50%;
          display: grid;
          place-items: center;
          background: rgba(148,163,184,0.08);
          color: #94a3b8;
          transition: transform .2s;
        }

        .expand-icon.open {
          transform: rotate(45deg);
        }

        .skill-plan {
          border-top: 1px solid rgba(148,163,184,0.08);
          padding: 18px;
        }

        .skill-stats {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 9px;
        }

        .skill-stats > div {
          background: rgba(15,23,42,0.7);
          padding: 12px;
          border-radius: 11px;
        }

        .skill-stats span {
          display: block;
          color: #64748b;
          font-size: 10px;
        }

        .skill-stats strong {
          display: block;
          margin-top: 4px;
          font-size: 14px;
        }

        .why-box {
          margin-top: 12px;
          padding: 14px;
          background: rgba(99,102,241,0.06);
          border-radius: 12px;
        }

        .why-box strong {
          font-size: 12px;
        }

        .why-box p {
          color: #94a3b8;
          font-size: 12px;
          margin: 5px 0 0;
        }

        .plan-section {
          margin-top: 20px;
        }

        .plan-section h4 {
          margin: 0 0 10px;
          font-size: 13px;
        }

        .concept-list {
          display: flex;
          flex-wrap: wrap;
          gap: 7px;
        }

        .concept {
          padding: 6px 9px;
          border-radius: 8px;
          background: rgba(148,163,184,0.07);
          color: #cbd5e1;
          font-size: 11px;
        }

        .resource-list,
        .practice-list {
          display: grid;
          gap: 8px;
        }

        .resource-card,
        .practice-card {
          display: flex;
          align-items: center;
          gap: 11px;
          padding: 12px;
          border-radius: 11px;
          background: rgba(2,6,23,0.5);
          border: 1px solid rgba(148,163,184,0.07);
          color: inherit;
          text-decoration: none;
          transition: .2s;
        }

        .resource-card:hover,
        .practice-card:hover {
          transform: translateY(-1px);
          border-color: rgba(129,140,248,0.35);
        }

        .resource-icon {
          width: 31px;
          height: 31px;
          border-radius: 9px;
          display: grid;
          place-items: center;
          background: rgba(6,182,212,0.12);
          color: #67e8f9;
        }

        .resource-card strong,
        .practice-card strong {
          display: block;
          font-size: 12px;
        }

        .resource-card span,
        .problem-info span {
          display: block;
          color: #64748b;
          font-size: 10px;
          margin-top: 3px;
        }

        .difficulty-label {
          margin-left: 8px;
          color: #818cf8;
          font-size: 10px;
          padding: 4px 7px;
          background: rgba(99,102,241,0.1);
          border-radius: 6px;
        }

        .problem-number {
          width: 34px;
          height: 34px;
          border-radius: 9px;
          display: grid;
          place-items: center;
          background: rgba(255,255,255,0.06);
          color: #cbd5e1;
          font-size: 11px;
          font-weight: 800;
        }

        .problem-info {
          flex: 1;
        }

        .difficulty {
          font-size: 9px;
          padding: 5px 7px;
          border-radius: 6px;
          background: rgba(34,197,94,0.1);
          color: #4ade80;
          font-weight: 800;
        }

        .difficulty.medium,
        .difficulty.easy-medium {
          background: rgba(245,158,11,0.1);
          color: #fbbf24;
        }

        .difficulty.hard,
        .difficulty.medium-hard {
          background: rgba(239,68,68,0.1);
          color: #f87171;
        }

        .no-practice {
          margin-top: 16px;
          padding: 13px;
          display: flex;
          gap: 9px;
          border-radius: 10px;
          background: rgba(14,165,233,0.06);
          color: #7dd3fc;
          font-size: 11px;
        }

        .no-practice p {
          margin: 0;
          color: #94a3b8;
        }

        .plan-footer {
          margin-top: 18px;
          padding-top: 14px;
          border-top: 1px solid rgba(148,163,184,0.08);
          display: flex;
          justify-content: space-between;
          gap: 12px;
          color: #64748b;
          font-size: 10px;
        }

        .plan-footer span:first-child {
          color: #34d399;
          font-weight: 700;
        }

        .roadmap {
          display: grid;
          gap: 12px;
        }

        .roadmap-item {
          position: relative;
          padding: 17px;
          padding-left: 56px;
          border-radius: 15px;
          background: rgba(2,6,23,0.38);
          border: 1px solid rgba(148,163,184,0.07);
        }

        .roadmap-number {
          position: absolute;
          left: 15px;
          top: 17px;
          width: 27px;
          height: 27px;
          border-radius: 50%;
          display: grid;
          place-items: center;
          background: rgba(99,102,241,0.14);
          color: #a5b4fc;
          font-size: 11px;
          font-weight: 900;
        }

        .roadmap-item.active {
          border-color: rgba(99,102,241,0.3);
          background: rgba(99,102,241,0.07);
        }

        .roadmap-item h3 {
          margin: 0;
          font-size: 14px;
        }

        .phase-status {
          display: inline-block;
          margin-top: 6px;
          font-size: 9px;
          text-transform: uppercase;
          letter-spacing: .1em;
          color: #818cf8;
          font-weight: 800;
        }

        .roadmap-item p {
          margin: 8px 0;
          color: #94a3b8;
          font-size: 11px;
          line-height: 1.5;
        }

        .roadmap-actions {
          display: flex;
          flex-wrap: wrap;
          gap: 6px;
        }

        .roadmap-action {
          font-size: 10px;
          color: #cbd5e1;
          padding: 5px 8px;
          border-radius: 7px;
          background: rgba(148,163,184,0.06);
        }

        .impact-tag {
          margin-top: 10px;
          display: inline-block;
          font-size: 10px;
          color: #34d399;
        }

        .opportunity-summary {
          display: grid;
          grid-template-columns: repeat(3, 1fr);
          gap: 8px;
          margin-bottom: 15px;
        }

        .opp-summary {
          padding: 13px;
          border-radius: 11px;
          background: rgba(2,6,23,0.4);
          text-align: center;
        }

        .opp-summary strong {
          display: block;
          font-size: 20px;
        }

        .opp-summary span {
          color: #64748b;
          font-size: 9px;
          text-transform: uppercase;
        }

        .opportunity-list {
          display: grid;
          gap: 10px;
        }

        .opportunity-card {
          padding: 17px;
          border-radius: 15px;
          background: rgba(2,6,23,0.35);
          border: 1px solid rgba(148,163,184,0.07);
        }

        .opportunity-top {
          display: flex;
          justify-content: space-between;
          gap: 15px;
        }

        .opportunity-top h3 {
          margin: 8px 0 4px;
          font-size: 15px;
        }

        .opportunity-meta {
          margin: 0;
          color: #64748b;
          font-size: 10px;
        }

        .tier {
          font-size: 9px;
          padding: 5px 7px;
          border-radius: 6px;
          font-weight: 800;
        }

        .tier.high {
          color: #34d399;
          background: rgba(34,197,94,0.1);
        }

        .tier.good {
          color: #60a5fa;
          background: rgba(59,130,246,0.1);
        }

        .tier.potential {
          color: #fbbf24;
          background: rgba(245,158,11,0.1);
        }

        .tier.low {
          color: #f87171;
          background: rgba(239,68,68,0.1);
        }

        .match-score {
          text-align: right;
          min-width: 70px;
        }

        .match-score strong {
          display: block;
          font-size: 24px;
          letter-spacing: -.04em;
        }

        .match-score span {
          color: #64748b;
          font-size: 9px;
        }

        .match-bars {
          display: grid;
          gap: 9px;
          margin-top: 15px;
        }

        .bar-label {
          display: flex;
          justify-content: space-between;
          color: #64748b;
          font-size: 9px;
          margin-bottom: 4px;
        }

        .bar-label strong {
          color: #94a3b8;
        }

        .bar {
          height: 5px;
          border-radius: 999px;
          background: rgba(148,163,184,0.08);
          overflow: hidden;
        }

        .bar div {
          height: 100%;
          border-radius: inherit;
          background: linear-gradient(
            90deg,
            #6366f1,
            #22d3ee
          );
        }

        .missing-skills {
          margin-top: 14px;
          padding: 11px;
          border-radius: 9px;
          background: rgba(239,68,68,0.04);
          font-size: 10px;
          color: #64748b;
        }

        .missing-skills > div {
          display: flex;
          flex-wrap: wrap;
          gap: 5px;
          margin-top: 7px;
        }

        .missing-skills span span,
        .missing-skills > div > span {
          color: #fca5a5;
          padding: 4px 6px;
          background: rgba(239,68,68,0.08);
          border-radius: 5px;
        }

        .opportunity-footer {
          display: flex;
          justify-content: space-between;
          margin-top: 14px;
          padding-top: 12px;
          border-top: 1px solid rgba(148,163,184,0.07);
          align-items: center;
        }

        .opportunity-footer span {
          color: #64748b;
          font-size: 10px;
        }

        .opportunity-footer button {
          border: 0;
          background: transparent;
          color: #818cf8;
          cursor: pointer;
          font-size: 10px;
          font-weight: 800;
        }

        .view-all {
          width: 100%;
          margin-top: 12px;
          padding: 11px;
          border-radius: 10px;
          border: 1px solid rgba(129,140,248,0.18);
          background: rgba(99,102,241,0.06);
          color: #a5b4fc;
          cursor: pointer;
          font-weight: 700;
          font-size: 11px;
        }

        .side-stack {
          display: grid;
          gap: 20px;
          align-content: start;
        }

        .career-target {
          padding: 20px;
          border-radius: 17px;
          background:
            linear-gradient(
              135deg,
              rgba(6,182,212,0.1),
              rgba(99,102,241,0.08)
            );
        }

        .career-target-label {
          color: #64748b;
          text-transform: uppercase;
          font-size: 9px;
          letter-spacing: .1em;
          font-weight: 800;
        }

        .career-target h2 {
          margin: 8px 0;
          font-size: 22px;
        }

        .career-target p {
          color: #94a3b8;
          font-size: 11px;
          line-height: 1.5;
          margin: 0;
        }

        .quick-list {
          display: grid;
          gap: 8px;
        }

        .quick-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 11px;
          border-radius: 10px;
          background: rgba(2,6,23,0.4);
        }

        .quick-item span {
          color: #64748b;
          font-size: 10px;
        }

        .quick-item strong {
          font-size: 12px;
        }

        .footnote {
          margin-top: 20px;
          color: #475569;
          font-size: 10px;
          line-height: 1.6;
        }

        .primary-button {
          border: 0;
          padding: 12px 18px;
          border-radius: 10px;
          background: #6366f1;
          color: white;
          font-weight: 800;
          cursor: pointer;
        }

        @media (max-width: 1050px) {
          .dashboard-grid {
            grid-template-columns: 1fr;
          }

          .side-stack {
            grid-template-columns: repeat(2, 1fr);
          }
        }

        @media (max-width: 800px) {
          .career-page {
            padding: 14px;
          }

          .hero-grid {
            grid-template-columns: 1fr;
          }

          .readiness-wrap {
            justify-content: flex-start;
          }

          .stat-grid {
            grid-template-columns: repeat(2, 1fr);
          }

          .side-stack {
            grid-template-columns: 1fr;
          }
        }

        @media (max-width: 560px) {
          .stat-grid,
          .position-grid,
          .skill-stats {
            grid-template-columns: 1fr;
          }

          .hero {
            padding: 22px;
          }

          .panel {
            padding: 16px;
          }

          .opportunity-top {
            flex-direction: column;
          }

          .match-score {
            text-align: left;
          }

          .plan-footer {
            flex-direction: column;
          }
        }
      `}</style>

      <div className="career-container">

        {/* ==================================================
            TOP BAR
        ================================================== */}

        <div className="top-nav">
          <div className="brand">
            <div className="brand-mark">
              S
            </div>

            <div>
              <h2>SkillBridge</h2>
              <span>Adaptive Career Intelligence</span>
            </div>
          </div>

          {mission?.ml_status?.synthetic_warning && (
            <div className="demo-badge">
              DEMO INTELLIGENCE
            </div>
          )}
        </div>

        {/* ==================================================
            HERO
        ================================================== */}

        <section className="hero">
          <div className="hero-grid">

            <div>
              <div className="eyebrow">
                Your Career Mission
              </div>

              <h1>{missionTitle}</h1>

              <p className="hero-subtitle">
                {mission?.career_mission?.mission_statement}
              </p>

              <div className="mission-line">
                <span className="mission-dot" />
                {readinessLabel} • Career path confidence{' '}
                {mission?.career_mission?.career_confidence || 0}%
              </div>
            </div>

            <div className="readiness-wrap">
              <div
                className="readiness-circle"
                style={readinessStyle}
              >
                <div className="readiness-content">
                  <span className="readiness-number">
                    {Math.round(readiness)}
                    <span className="readiness-percent">
                      %
                    </span>
                  </span>

                  <span className="readiness-label">
                    Readiness
                  </span>
                </div>
              </div>
            </div>

          </div>

          <div className="stat-grid">
            <div className="stat">
              <span>Opportunities</span>
              <strong>{totalOpportunities}</strong>
              <small>currently active</small>
            </div>

            <div className="stat">
              <span>High fit</span>
              <strong>{highFitCount}</strong>
              <small>strongest targets</small>
            </div>

            <div className="stat">
              <span>Skills tracked</span>
              <strong>{snapshot.skill_count || 0}</strong>
              <small>
                {snapshot.verified_skill_count || 0} verified
              </small>
            </div>

            <div className="stat">
              <span>Projects</span>
              <strong>{snapshot.project_count || 0}</strong>
              <small>portfolio evidence</small>
            </div>
          </div>
        </section>

        {mission?.ml_status?.synthetic_warning && (
          <div className="warning">
            <span>⚠</span>

            <div>
              <strong>Demo intelligence is active.</strong>
              <br />
              Opportunity predictions currently use synthetic
              training data. They are for product demonstration
              and personalization only — not real hiring or
              selection decisions.
            </div>
          </div>
        )}

        {/* ==================================================
            ML INTELLIGENCE
        ================================================== */}

        <MLIntelligencePanel />

        {/* ==================================================
            MAIN GRID
        ================================================== */}

        <div className="dashboard-grid">

          <main>

            {/* ==================================================
                NEXT ACTION
            ================================================== */}

            <section className="panel">
              <div className="panel-title">
                <div>
                  <h2>Next Best Action</h2>
                  <p>
                    The single action with the highest current
                    impact on your mission.
                  </p>
                </div>
              </div>

              <div className="next-action">
                <span className="action-label">
                  Do this next
                </span>

                <h3>
                  {nextAction?.title}
                </h3>

                <p>
                  {nextAction?.reason}
                </p>

                <button
                  className="action-button"
                  onClick={() => {
                    if (topBottleneck) {
                      document
                        .getElementById(
                          'bottlenecks'
                        )
                        ?.scrollIntoView({
                          behavior: 'smooth'
                        })
                    }
                  }}
                >
                  Start this mission →
                </button>
              </div>
            </section>

            {/* ==================================================
                CURRENT POSITION
            ================================================== */}

            <section className="panel">
              <div className="panel-title">
                <div>
                  <h2>Your Current Position</h2>
                  <p>
                    What SkillBridge currently knows about your
                    career readiness.
                  </p>
                </div>
              </div>

              <div className="position-grid">

                <div className="position-item">
                  <span>Profile completion</span>
                  <strong>
                    {formatNumber(
                      snapshot.profile_completion
                    )}%
                  </strong>
                </div>

                <div className="position-item">
                  <span>Average proficiency</span>
                  <strong>
                    {formatNumber(
                      snapshot.average_proficiency,
                      1
                    )}/5
                  </strong>
                </div>

                <div className="position-item">
                  <span>Assessment average</span>
                  <strong>
                    {formatNumber(
                      snapshot.assessment_average
                    )}%
                  </strong>
                </div>

                <div className="position-item">
                  <span>Average opportunity match</span>
                  <strong>
                    {formatNumber(
                      snapshot.average_match_score
                    )}%
                  </strong>
                </div>

              </div>
            </section>

            {/* ==================================================
                TABS
            ================================================== */}

            <section className="panel">
              <div className="tabs">
                <button
                  className={`tab ${
                    activeTab === 'mission'
                      ? 'active'
                      : ''
                  }`}
                  onClick={() =>
                    setActiveTab('mission')
                  }
                >
                  Skill Mission
                </button>

                <button
                  className={`tab ${
                    activeTab === 'roadmap'
                      ? 'active'
                      : ''
                  }`}
                  onClick={() =>
                    setActiveTab('roadmap')
                  }
                >
                  Roadmap
                </button>

                <button
                  className={`tab ${
                    activeTab === 'opportunities'
                      ? 'active'
                      : ''
                  }`}
                  onClick={() =>
                    setActiveTab('opportunities')
                  }
                >
                  Opportunities
                </button>
              </div>

              {/* ==================================================
                  SKILL MISSION
              ================================================== */}

              {activeTab === 'mission' && (
                <div id="bottlenecks">

                  <div className="panel-title">
                    <div>
                      <h2>Biggest Skill Bottlenecks</h2>

                      <p>
                        These gaps currently block the largest
                        number of opportunities.
                      </p>
                    </div>
                  </div>

                  <div className="bottleneck-list">
                    {bottlenecks.map(
                      (bottleneck, index) => (
                        <SkillPlan
                          key={`${bottleneck.skill}-${index}`}
                          bottleneck={bottleneck}
                        />
                      )
                    )}
                  </div>

                  {bottlenecks.length === 0 && (
                    <div className="no-practice">
                      <span>✓</span>
                      <p>
                        No major skill bottlenecks detected.
                        Continue building projects and
                        completing assessments.
                      </p>
                    </div>
                  )}

                </div>
              )}

              {/* ==================================================
                  ROADMAP
              ================================================== */}

              {activeTab === 'roadmap' && (
                <div>

                  <div className="panel-title">
                    <div>
                      <h2>Adaptive Career Roadmap</h2>

                      <p>
                        Your path changes as your skills,
                        projects and outcomes change.
                      </p>
                    </div>
                  </div>

                  <div className="roadmap">

                    {roadmap.map(
                      (phase) => (
                        <div
                          key={phase.phase}
                          className={`roadmap-item ${
                            getPhaseClass(
                              phase.status
                            )
                          }`}
                        >
                          <div className="roadmap-number">
                            {phase.phase}
                          </div>

                          <h3>
                            {phase.title}
                          </h3>

                          <span className="phase-status">
                            {phase.status.replace(
                              '_',
                              ' '
                            )}
                          </span>

                          <p>
                            {phase.goal}
                          </p>

                          <div className="roadmap-actions">
                            {phase.actions?.map(
                              (action, index) => (
                                <span
                                  key={index}
                                  className="roadmap-action"
                                >
                                  {action}
                                </span>
                              )
                            )}
                          </div>

                          {phase.estimated_impact > 0 && (
                            <span className="impact-tag">
                              Estimated impact +
                              {phase.estimated_impact}
                              pts*
                            </span>
                          )}
                        </div>
                      )
                    )}

                  </div>

                </div>
              )}

              {/* ==================================================
                  OPPORTUNITIES
              ================================================== */}

              {activeTab === 'opportunities' && (
                <div>

                  <div className="panel-title">
                    <div>
                      <h2>Opportunity Intelligence</h2>

                      <p>
                        Prioritize opportunities based on your
                        current fit.
                      </p>
                    </div>
                  </div>

                  <div className="opportunity-summary">

                    <div className="opp-summary">
                      <strong>
                        {highFitCount}
                      </strong>
                      <span>High fit</span>
                    </div>

                    <div className="opp-summary">
                      <strong>
                        {goodFitCount}
                      </strong>
                      <span>Good fit</span>
                    </div>

                    <div className="opp-summary">
                      <strong>
                        {totalOpportunities}
                      </strong>
                      <span>Total</span>
                    </div>

                  </div>

                  <div className="opportunity-list">
                    {visibleOpportunities.map(
                      (opportunity) => (
                        <OpportunityCard
                          key={
                            opportunity.opportunity_id
                          }
                          opportunity={
                            opportunity
                          }
                        />
                      )
                    )}
                  </div>

                  {allOpportunities.length > 6 && (
                    <button
                      className="view-all"
                      onClick={() =>
                        setShowAllOpportunities(
                          !showAllOpportunities
                        )
                      }
                    >
                      {showAllOpportunities
                        ? 'Show fewer opportunities'
                        : `View all ${allOpportunities.length} opportunities`}
                    </button>
                  )}

                </div>
              )}

            </section>

          </main>

          {/* ==================================================
              RIGHT SIDEBAR
          ================================================== */}

          <aside className="side-stack">

            <section className="panel">
              <div className="career-target">
                <span className="career-target-label">
                  Target Career
                </span>

                <h2>
                  {missionTitle}
                </h2>

                <p>
                  Your current profile is being optimized
                  toward this career path.
                </p>
              </div>
            </section>

            <section className="panel">
              <div className="panel-title">
                <div>
                  <h2>Mission Pulse</h2>
                  <p>Live profile signals</p>
                </div>
              </div>

              <div className="quick-list">

                <div className="quick-item">
                  <span>Profile</span>
                  <strong>
                    {snapshot.profile_completion || 0}%
                  </strong>
                </div>

                <div className="quick-item">
                  <span>Skills</span>
                  <strong>
                    {snapshot.skill_count || 0}
                  </strong>
                </div>

                <div className="quick-item">
                  <span>Verified</span>
                  <strong>
                    {snapshot.verified_skill_count || 0}
                  </strong>
                </div>

                <div className="quick-item">
                  <span>Projects</span>
                  <strong>
                    {snapshot.project_count || 0}
                  </strong>
                </div>

                <div className="quick-item">
                  <span>Assessments</span>
                  <strong>
                    {snapshot.assessment_average || 0}%
                  </strong>
                </div>

              </div>
            </section>

            <section className="panel">
              <div className="panel-title">
                <div>
                  <h2>What unlocks next?</h2>
                  <p>
                    Highest-impact improvement
                  </p>
                </div>
              </div>

              {topBottleneck ? (
                <div className="next-action">
                  <span className="action-label">
                    Biggest bottleneck
                  </span>

                  <h3>
                    {topBottleneck.skill}
                  </h3>

                  <p>
                    Improve this skill to potentially
                    affect{' '}
                    {topBottleneck.opportunities_affected}{' '}
                    opportunities.
                  </p>
                </div>
              ) : (
                <p>
                  Continue building evidence and
                  completing assessments.
                </p>
              )}
            </section>

          </aside>

        </div>

        <div className="footnote">
          * Opportunity/readiness impact figures are estimates
          generated from the current demo intelligence and
          should not be interpreted as guarantees of selection.
          Your mission is recalculated as your skills,
          assessments, projects and opportunities change.
        </div>

      </div>
    </div>
  )
}