
import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Eye, EyeOff, ArrowLeft, Mail, KeyRound } from 'lucide-react'
import api from '../api/axios'
import AuthShell from '../components/AuthShell'

export default function ForgotPasswordPage() {
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [otp, setOtp] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [confirmPassword, setConfirmPassword] = useState('')
  const [showPassword, setShowPassword] = useState(false)
  const [stage, setStage] = useState('request')
  const [submitting, setSubmitting] = useState(false)

  const normalizedEmail = email.trim().toLowerCase()

  const requestOtp = async (event) => {
    event.preventDefault()

    if (!normalizedEmail.endsWith('@gmail.com')) {
      toast.error('Please enter a valid Gmail address.')
      return
    }

    setSubmitting(true)

    try {
      const response = await api.post('/auth/request-password-reset', {
        email: normalizedEmail,
      })

      toast.success(
        response.data?.message ||
          'If your account is eligible, a reset code will be sent.'
      )

      setStage('reset')
    } catch (error) {
      toast.error(
        error.response?.data?.detail ||
          'Could not request a reset code. Please try again.'
      )
    } finally {
      setSubmitting(false)
    }
  }

  const resetPassword = async (event) => {
    event.preventDefault()

    if (!/^\d{6}$/.test(otp.trim())) {
      toast.error('Enter the six-digit code from your email.')
      return
    }

    if (newPassword.length < 8) {
      toast.error('Your password must contain at least 8 characters.')
      return
    }

    if (
      !/[a-z]/.test(newPassword) ||
      !/[A-Z]/.test(newPassword) ||
      !/\d/.test(newPassword) ||
      !/[^A-Za-z0-9]/.test(newPassword)
    ) {
      toast.error(
        'Use uppercase, lowercase, a number, and a special character.'
      )
      return
    }

    if (newPassword !== confirmPassword) {
      toast.error('The passwords do not match.')
      return
    }

    setSubmitting(true)

    try {
      const response = await api.post('/auth/reset-password', {
        email: normalizedEmail,
        otp: otp.trim(),
        new_password: newPassword,
      })

      toast.success(
        response.data?.message || 'Password reset successful.'
      )

      navigate('/login', { replace: true })
    } catch (error) {
      toast.error(
        error.response?.data?.detail ||
          'Could not reset your password. Check the code and try again.'
      )
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthShell
      title={stage === 'request' ? 'Forgot password?' : 'Reset your password'}
      subtitle={
        stage === 'request'
          ? 'Enter your registered Gmail address to request a reset code.'
          : `Enter the six-digit code sent to ${normalizedEmail} and choose a new password.`
      }
      footer={
        <Link
          to="/login"
          className="inline-flex items-center gap-2 text-sm font-medium"
        >
          <ArrowLeft size={16} />
          Back to login
        </Link>
      }
    >
      {stage === 'request' ? (
        <form onSubmit={requestOtp} className="space-y-5">
          <div>
            <label
              htmlFor="reset-email"
              className="mb-1 block text-sm font-medium"
            >
              Registered Gmail address
            </label>

            <div className="relative">
              <Mail
                size={18}
                className="absolute left-3 top-1/2 -translate-y-1/2 opacity-60"
              />
              <input
                id="reset-email"
                type="email"
                required
                autoComplete="email"
                placeholder="you@gmail.com"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                className="w-full rounded-lg border py-3 pl-10 pr-3"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white disabled:opacity-60"
          >
            {submitting ? 'Requesting code...' : 'Send reset code'}
          </button>
        </form>
      ) : (
        <form onSubmit={resetPassword} className="space-y-5">
          <div>
            <label
              htmlFor="reset-otp"
              className="mb-1 block text-sm font-medium"
            >
              Six-digit reset code
            </label>

            <div className="relative">
              <KeyRound
                size={18}
                className="absolute left-3 top-1/2 -translate-y-1/2 opacity-60"
              />
              <input
                id="reset-otp"
                type="text"
                inputMode="numeric"
                autoComplete="one-time-code"
                maxLength={6}
                pattern="[0-9]{6}"
                required
                placeholder="123456"
                value={otp}
                onChange={(event) =>
                  setOtp(event.target.value.replace(/\D/g, '').slice(0, 6))
                }
                className="w-full rounded-lg border py-3 pl-10 pr-3"
              />
            </div>
          </div>

          <div>
            <label
              htmlFor="new-password"
              className="mb-1 block text-sm font-medium"
            >
              New password
            </label>

            <div className="relative">
              <input
                id="new-password"
                type={showPassword ? 'text' : 'password'}
                required
                autoComplete="new-password"
                minLength={8}
                value={newPassword}
                onChange={(event) => setNewPassword(event.target.value)}
                placeholder="Enter your new password"
                className="w-full rounded-lg border py-3 pl-3 pr-12"
              />

              <button
                type="button"
                onClick={() => setShowPassword((value) => !value)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
                className="absolute right-3 top-1/2 -translate-y-1/2"
              >
                {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
              </button>
            </div>

            <p className="mt-1 text-xs opacity-70">
              At least 8 characters, including uppercase, lowercase, a number,
              and a special character.
            </p>
          </div>

          <div>
            <label
              htmlFor="confirm-password"
              className="mb-1 block text-sm font-medium"
            >
              Confirm new password
            </label>

            <input
              id="confirm-password"
              type="password"
              required
              autoComplete="new-password"
              minLength={8}
              value={confirmPassword}
              onChange={(event) => setConfirmPassword(event.target.value)}
              placeholder="Re-enter your new password"
              className="w-full rounded-lg border px-3 py-3"
            />
          </div>

          <button
            type="submit"
            disabled={submitting}
            className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white disabled:opacity-60"
          >
            {submitting ? 'Resetting password...' : 'Reset password'}
          </button>

          <button
            type="button"
            disabled={submitting}
            onClick={() => {
              setStage('request')
              setOtp('')
              setNewPassword('')
              setConfirmPassword('')
            }}
            className="w-full text-sm font-medium"
          >
            Use a different email address
          </button>
        </form>
      )}
    </AuthShell>
  )
}
