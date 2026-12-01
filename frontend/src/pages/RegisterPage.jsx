
import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../context/AuthContext'

const Required = () => <span style={{ color: '#dc2626' }}> *</span>

export default function RegisterPage() {
  const navigate = useNavigate()
  const { register, verifyEmail, resendVerification } = useAuth()

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    confirm_password: '',
    role: 'student',
    linkedin_url: '',
    github_url: '',

    college_name: '',
    department: '',
    year_of_study: '',
    graduation_year: '',
    cgpa: '',
    preferred_role: '',
    preferred_location: '',

    company_name: '',
    company_website: '',
    company_description: '',
    industry: '',
    company_size: '',
    headquarters_location: '',

    designation: '',
  })

  const [loading, setLoading] = useState(false)
  const [otpLoading, setOtpLoading] = useState(false)
  const [otpStep, setOtpStep] = useState(false)
  const [otp, setOtp] = useState('')
  const [otpEmail, setOtpEmail] = useState('')
  const [resendCooldown, setResendCooldown] = useState(0)
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)

  useEffect(() => {
    if (resendCooldown <= 0) return

    const timer = setTimeout(() => {
      setResendCooldown((seconds) => Math.max(0, seconds - 1))
    }, 1000)

    return () => clearTimeout(timer)
  }, [resendCooldown])

  const updateField = (event) => {
    const { name, value } = event.target

    setForm((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  const getErrorMessage = (error, fallback) => {
    const detail = error?.response?.data?.detail

    if (typeof detail === 'string') return detail

    if (Array.isArray(detail)) {
      return detail.map((item) => item.msg).join(', ')
    }

    return fallback
  }

  const isValidWebsite = (value, domain = null) => {
    try {
      const parsed = new URL(value.trim())
      const hostname = parsed.hostname.toLowerCase()

      if (!['http:', 'https:'].includes(parsed.protocol)) return false
      if (!hostname.includes('.') || /\s/.test(value)) return false

      if (domain) {
        return hostname === domain || hostname.endsWith(`.${domain}`)
      }

      return true
    } catch {
      return false
    }
  }

  const validate = () => {
    const name = form.full_name.trim()
    const email = form.email.trim().toLowerCase()

    if (name.length < 2 || name.length > 100) {
      toast.error('Name must contain 2–100 characters.')
      return false
    }

    if (!/^[^\s@]+@gmail\.com$/i.test(email)) {
      toast.error('Please enter a valid Gmail address.')
      return false
    }

    if (
      form.password.length < 8 ||
      !/[A-Z]/.test(form.password) ||
      !/[a-z]/.test(form.password) ||
      !/[0-9]/.test(form.password) ||
      !/[^A-Za-z0-9]/.test(form.password)
    ) {
      toast.error(
        'Password needs 8 characters, uppercase, lowercase, number and special character.'
      )
      return false
    }

    if (form.password !== form.confirm_password) {
      toast.error('Passwords do not match.')
      return false
    }

    if (!form.linkedin_url.trim() || !isValidWebsite(form.linkedin_url, 'linkedin.com')) {
      toast.error('Enter a valid LinkedIn profile URL.')
      return false
    }

    if (!form.github_url.trim() || !isValidWebsite(form.github_url, 'github.com')) {
      toast.error('Enter a valid GitHub profile URL.')
      return false
    }

    if (form.role === 'student') {
      if (!form.college_name.trim()) {
        toast.error('Please enter your college name.')
        return false
      }

      if (!form.graduation_year) {
        toast.error('Please enter your graduation year.')
        return false
      }

      const graduationYear = Number(form.graduation_year)

      if (
        !Number.isInteger(graduationYear) ||
        graduationYear < 2000 ||
        graduationYear > 2100
      ) {
        toast.error('Please enter a valid graduation year.')
        return false
      }

      if (
        form.cgpa !== '' &&
        (!Number.isFinite(Number(form.cgpa)) ||
          Number(form.cgpa) < 0 ||
          Number(form.cgpa) > 10)
      ) {
        toast.error('CGPA must be between 0 and 10.')
        return false
      }

      if (
        form.year_of_study &&
        !['1', '2', '3', '4', '5', '6'].includes(form.year_of_study)
      ) {
        toast.error('Please select a valid year of study.')
        return false
      }
    }

    if (form.role === 'faculty' && !form.college_name.trim()) {
      toast.error('Please enter your college or institution name.')
      return false
    }

    if (form.role === 'company') {
      if (!form.company_name.trim()) {
        toast.error('Please enter your company name.')
        return false
      }

      if (!form.company_website.trim() || !isValidWebsite(form.company_website)) {
        toast.error('Enter a valid company website starting with https:// or http://.')
        return false
      }

      if (!form.headquarters_location.trim()) {
        toast.error('Please enter your company location.')
        return false
      }
    }

    return true
  }

  const handleSubmit = async (event) => {
    event.preventDefault()

    if (loading || !validate()) return

    setLoading(true)

    try {
      const payload = {
        full_name: form.full_name.trim(),
        email: form.email.trim().toLowerCase(),
        password: form.password,
        confirm_password: form.confirm_password,
        role: form.role,
        linkedin_url: form.linkedin_url.trim(),
        github_url: form.github_url.trim(),
      }

      if (form.role === 'student') {
        payload.college_name = form.college_name.trim()
        payload.department = form.department.trim() || null
        payload.year_of_study = form.year_of_study
          ? Number(form.year_of_study)
          : null
        payload.graduation_year = Number(form.graduation_year)
        payload.cgpa = form.cgpa !== '' ? Number(form.cgpa) : null
        payload.preferred_role = form.preferred_role.trim() || null
        payload.preferred_location = form.preferred_location.trim() || null
      }

      if (form.role === 'company') {
        payload.company_name = form.company_name.trim()
        payload.company_website = form.company_website.trim()
        payload.company_description = form.company_description.trim() || null
        payload.industry = form.industry.trim() || null
        payload.company_size = form.company_size || null
        payload.headquarters_location = form.headquarters_location.trim()
      }

      if (form.role === 'faculty') {
        payload.college_name = form.college_name.trim()
        payload.department = form.department.trim() || null
        payload.designation = form.designation.trim() || null
      }

      await register(payload)

      setOtpEmail(payload.email)
      setOtp('')
      setOtpStep(true)
      setResendCooldown(60)

      toast.success('Verification code sent! Check your Gmail.')
    } catch (error) {
      toast.error(getErrorMessage(error, 'Registration failed. Please try again.'))
    } finally {
      setLoading(false)
    }
  }

  const handleVerifyOtp = async (event) => {
    event.preventDefault()

    if (otpLoading) return

    if (!/^\d{6}$/.test(otp.trim())) {
      toast.error('Enter the six-digit verification code.')
      return
    }

    setOtpLoading(true)

    try {
      const verifiedUser = await verifyEmail(otpEmail, otp.trim())

      toast.success('Email verified successfully!')

      const dashboards = {
        student: '/student/dashboard',
        company: '/company/dashboard',
        faculty: '/faculty/dashboard',
      }

      navigate(dashboards[verifiedUser.role] || '/login', {
        replace: true,
      })
    } catch (error) {
      toast.error(
        getErrorMessage(error, 'Verification failed. Check your code and try again.')
      )
    } finally {
      setOtpLoading(false)
    }
  }

  const handleResendOtp = async () => {
    if (resendCooldown > 0 || otpLoading) return

    setOtpLoading(true)

    try {
      await resendVerification(otpEmail)
      setResendCooldown(60)
      setOtp('')

      toast.success('If eligible, a new verification code has been sent.')
    } catch (error) {
      toast.error(getErrorMessage(error, 'Could not resend the code. Please try again.'))
    } finally {
      setOtpLoading(false)
    }
  }

  const RequiredLabel = ({ children }) => (
    <>
      {children}
      <Required />
    </>
  )

  if (otpStep) {
    return (
      <div className="auth-page">
        <div className="auth-card">
          <div className="auth-header">
            <h1>SKILLBRIDGE</h1>
            <p>Verify your email address</p>
          </div>

          <form onSubmit={handleVerifyOtp}>
            <div className="form-group">
              <label className="label-field" htmlFor="otp">
                Six-Digit Verification Code
                <Required />
              </label>

              <input
                id="otp"
                className="input-field"
                type="text"
                inputMode="numeric"
                autoComplete="one-time-code"
                value={otp}
                onChange={(event) =>
                  setOtp(event.target.value.replace(/\D/g, '').slice(0, 6))
                }
                placeholder="Enter 6-digit code"
                maxLength={6}
                required
                disabled={otpLoading}
              />

              <small>
                We sent a code to {otpEmail}. The code expires in 10 minutes.
              </small>
            </div>

            <button
              className="primary-button"
              type="submit"
              disabled={otpLoading || otp.length !== 6}
            >
              {otpLoading ? 'Verifying...' : 'Verify Email'}
            </button>
          </form>

          <div className="auth-footer">
            <p>Didn't receive the code?</p>

            <button
              type="button"
              className="password-toggle"
              onClick={handleResendOtp}
              disabled={otpLoading || resendCooldown > 0}
            >
              {resendCooldown > 0
                ? `Resend in ${resendCooldown}s`
                : 'Resend Code'}
            </button>

            <p>
              <button
                type="button"
                className="password-toggle"
                onClick={() => {
                  setOtpStep(false)
                  setOtp('')
                }}
                disabled={otpLoading}
              >
                Back to registration
              </button>
            </p>

            <p>
              <Link to="/login">Go to Login</Link>
            </p>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-header">
          <h1>SKILLBRIDGE</h1>
          <p>Create your SkillBridge account</p>
        </div>

        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label className="label-field" htmlFor="role">
              Account Type
              <Required />
            </label>

            <select
              id="role"
              className="input-field"
              name="role"
              value={form.role}
              onChange={updateField}
              disabled={loading}
              required
            >
              <option value="student">Student</option>
              <option value="company">Company</option>
              <option value="faculty">Faculty</option>
            </select>
          </div>

          <div className="form-group">
            <label className="label-field" htmlFor="full_name">
              <RequiredLabel>Full Name</RequiredLabel>
            </label>

            <input
              id="full_name"
              className="input-field"
              type="text"
              name="full_name"
              value={form.full_name}
              onChange={updateField}
              placeholder="Enter your full name"
              autoComplete="name"
              minLength={2}
              maxLength={100}
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label className="label-field" htmlFor="email">
              <RequiredLabel>Gmail Address</RequiredLabel>
            </label>

            <input
              id="email"
              className="input-field"
              type="email"
              name="email"
              value={form.email}
              onChange={updateField}
              placeholder="yourname@gmail.com"
              autoComplete="email"
              required
              disabled={loading}
            />

            <small>Use a Gmail address ending with @gmail.com.</small>
          </div>

          {form.role === 'student' && (
            <>
              <div className="form-group">
                <label className="label-field" htmlFor="college_name">
                  <RequiredLabel>College Name</RequiredLabel>
                </label>

                <input
                  id="college_name"
                  className="input-field"
                  type="text"
                  name="college_name"
                  value={form.college_name}
                  onChange={updateField}
                  placeholder="Enter your college"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="department">
                  Department
                </label>

                <input
                  id="department"
                  className="input-field"
                  type="text"
                  name="department"
                  value={form.department}
                  onChange={updateField}
                  placeholder="Computer Science and Engineering"
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="year_of_study">
                  Year of Study
                </label>

                <select
                  id="year_of_study"
                  className="input-field"
                  name="year_of_study"
                  value={form.year_of_study}
                  onChange={updateField}
                  disabled={loading}
                >
                  <option value="">Select year</option>
                  <option value="1">1st Year</option>
                  <option value="2">2nd Year</option>
                  <option value="3">3rd Year</option>
                  <option value="4">4th Year</option>
                  <option value="5">5th Year</option>
                  <option value="6">6th Year</option>
                </select>
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="graduation_year">
                  <RequiredLabel>Graduation Year</RequiredLabel>
                </label>

                <input
                  id="graduation_year"
                  className="input-field"
                  type="number"
                  name="graduation_year"
                  value={form.graduation_year}
                  onChange={updateField}
                  min="2000"
                  max="2100"
                  placeholder="2028"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="cgpa">
                  CGPA (out of 10)
                </label>

                <input
                  id="cgpa"
                  className="input-field"
                  type="number"
                  name="cgpa"
                  value={form.cgpa}
                  onChange={updateField}
                  min="0"
                  max="10"
                  step="0.01"
                  placeholder="8.5"
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="preferred_role">
                  Preferred Job Role
                </label>

                <input
                  id="preferred_role"
                  className="input-field"
                  type="text"
                  name="preferred_role"
                  value={form.preferred_role}
                  onChange={updateField}
                  placeholder="Software Developer"
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="preferred_location">
                  Preferred Location
                </label>

                <input
                  id="preferred_location"
                  className="input-field"
                  type="text"
                  name="preferred_location"
                  value={form.preferred_location}
                  onChange={updateField}
                  placeholder="Bengaluru, India"
                  disabled={loading}
                />
              </div>
            </>
          )}

          {form.role === 'company' && (
            <>
              <div className="form-group">
                <label className="label-field" htmlFor="company_name">
                  <RequiredLabel>Company Name</RequiredLabel>
                </label>

                <input
                  id="company_name"
                  className="input-field"
                  type="text"
                  name="company_name"
                  value={form.company_name}
                  onChange={updateField}
                  placeholder="Enter your registered company name"
                  autoComplete="organization"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="company_website">
                  <RequiredLabel>Company Website</RequiredLabel>
                </label>

                <input
                  id="company_website"
                  className="input-field"
                  type="url"
                  name="company_website"
                  value={form.company_website}
                  onChange={updateField}
                  placeholder="https://example.com"
                  autoComplete="url"
                  required
                  disabled={loading}
                />

                <small>Include https:// or http:// in your website address.</small>
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="headquarters_location">
                  <RequiredLabel>Company Location</RequiredLabel>
                </label>

                <input
                  id="headquarters_location"
                  className="input-field"
                  type="text"
                  name="headquarters_location"
                  value={form.headquarters_location}
                  onChange={updateField}
                  placeholder="Bengaluru, India"
                  autoComplete="address-level2"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="industry">
                  Industry
                </label>

                <input
                  id="industry"
                  className="input-field"
                  type="text"
                  name="industry"
                  value={form.industry}
                  onChange={updateField}
                  placeholder="Information Technology"
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="company_size">
                  Company Size
                </label>

                <select
                  id="company_size"
                  className="input-field"
                  name="company_size"
                  value={form.company_size}
                  onChange={updateField}
                  disabled={loading}
                >
                  <option value="">Select company size</option>
                  <option value="1-10">1–10</option>
                  <option value="11-50">11–50</option>
                  <option value="51-200">51–200</option>
                  <option value="201-500">201–500</option>
                  <option value="501-1000">501–1000</option>
                  <option value="1000+">1000+</option>
                </select>
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="company_description">
                  Company Description
                </label>

                <textarea
                  id="company_description"
                  className="input-field"
                  name="company_description"
                  value={form.company_description}
                  onChange={updateField}
                  placeholder="Tell us about your company"
                  rows={4}
                  disabled={loading}
                />
              </div>
            </>
          )}

          {form.role === 'faculty' && (
            <>
              <div className="form-group">
                <label className="label-field" htmlFor="faculty_college">
                  <RequiredLabel>College / Institution</RequiredLabel>
                </label>

                <input
                  id="faculty_college"
                  className="input-field"
                  type="text"
                  name="college_name"
                  value={form.college_name}
                  onChange={updateField}
                  placeholder="Enter institution name"
                  required
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="faculty_department">
                  Department
                </label>

                <input
                  id="faculty_department"
                  className="input-field"
                  type="text"
                  name="department"
                  value={form.department}
                  onChange={updateField}
                  placeholder="Computer Science and Engineering"
                  disabled={loading}
                />
              </div>

              <div className="form-group">
                <label className="label-field" htmlFor="designation">
                  Designation
                </label>

                <input
                  id="designation"
                  className="input-field"
                  type="text"
                  name="designation"
                  value={form.designation}
                  onChange={updateField}
                  placeholder="Professor / Placement Coordinator"
                  disabled={loading}
                />
              </div>
            </>
          )}

          <div className="form-group">
            <label className="label-field" htmlFor="linkedin_url">
              <RequiredLabel>LinkedIn Profile</RequiredLabel>
            </label>

            <input
              id="linkedin_url"
              className="input-field"
              type="url"
              name="linkedin_url"
              value={form.linkedin_url}
              onChange={updateField}
              placeholder="https://www.linkedin.com/in/your-profile"
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label className="label-field" htmlFor="github_url">
              <RequiredLabel>GitHub Profile</RequiredLabel>
            </label>

            <input
              id="github_url"
              className="input-field"
              type="url"
              name="github_url"
              value={form.github_url}
              onChange={updateField}
              placeholder="https://github.com/your-username"
              required
              disabled={loading}
            />
          </div>

          <div className="form-group">
            <label className="label-field" htmlFor="password">
              <RequiredLabel>Password</RequiredLabel>
            </label>

            <div className="password-wrapper">
              <input
                id="password"
                className="input-field"
                type={showPassword ? 'text' : 'password'}
                name="password"
                value={form.password}
                onChange={updateField}
                placeholder="Create a strong password"
                autoComplete="new-password"
                minLength={8}
                required
                disabled={loading}
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowPassword((value) => !value)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                disabled={loading}
              >
                {showPassword ? 'Hide' : 'Show'}
              </button>
            </div>
          </div>

          <div className="form-group">
            <label className="label-field" htmlFor="confirm_password">
              <RequiredLabel>Confirm Password</RequiredLabel>
            </label>

            <div className="password-wrapper">
              <input
                id="confirm_password"
                className="input-field"
                type={showConfirmPassword ? 'text' : 'password'}
                name="confirm_password"
                value={form.confirm_password}
                onChange={updateField}
                placeholder="Enter your password again"
                autoComplete="new-password"
                minLength={8}
                required
                disabled={loading}
              />

              <button
                type="button"
                className="password-toggle"
                onClick={() => setShowConfirmPassword((value) => !value)}
                aria-label={
                  showConfirmPassword
                    ? 'Hide confirmation password'
                    : 'Show confirmation password'
                }
                disabled={loading}
              >
                {showConfirmPassword ? 'Hide' : 'Show'}
              </button>
            </div>
          </div>

          <div className="password-rules">
            <p>Password must contain:</p>
            <ul>
              <li>At least 8 characters</li>
              <li>One uppercase letter</li>
              <li>One lowercase letter</li>
              <li>One number</li>
              <li>One special character</li>
            </ul>
          </div>

          <button
            className="primary-button"
            type="submit"
            disabled={loading}
          >
            {loading
              ? 'Creating Account...'
              : `Create ${
                  form.role.charAt(0).toUpperCase() + form.role.slice(1)
                } Account`}
          </button>
        </form>

        <div className="auth-footer">
          <p>Already have an account?</p>
          <Link to="/login">Login</Link>
        </div>
      </div>
    </div>
  )
}
