
import { useState } from 'react'
import { useForm } from 'react-hook-form'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Eye, EyeOff, ArrowRight } from 'lucide-react'

import { useAuth } from '../context/AuthContext'
import { homeForRole } from '../utils/roles'
import AuthShell from '../components/AuthShell'

export default function LoginPage() {
  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm()

  const { login } = useAuth()
  const navigate = useNavigate()

  const [submitting, setSubmitting] = useState(false)
  const [showPassword, setShowPassword] = useState(false)

  const onSubmit = async (data) => {
    setSubmitting(true)

    try {
      const user = await login(
        data.email.trim().toLowerCase(),
        data.password
      )

      toast.success('Login successful!')

      navigate(homeForRole(user.role), { replace: true })
    } catch (error) {
      const message =
        error.response?.data?.detail ||
        error.message ||
        'Login failed. Please check your credentials and try again.'

      if (
        typeof message === 'string' &&
        message.toLowerCase().includes('verify your email')
      ) {
        toast.error('Please verify your email before logging in.')
      } else {
        toast.error(
          typeof message === 'string'
            ? message
            : 'Login failed. Please try again.'
        )
      }
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <AuthShell
      title="Welcome back"
      subtitle="Log in to continue to SkillBridge."
      footer={
        <>
          New here?{' '}
          <Link
            to="/register"
            className="font-semibold text-blue-600 hover:underline"
          >
            Create an account
          </Link>
        </>
      }
    >
      <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
        {/* Gmail address */}
        <div>
          <label
            htmlFor="email"
            className="mb-1 block text-sm font-medium"
          >
            Gmail address
          </label>

          <input
            id="email"
            type="email"
            autoComplete="email"
            placeholder="you@gmail.com"
            className="w-full rounded-lg border px-4 py-3 outline-none focus:ring-2 focus:ring-blue-500"
            {...register('email', {
              required: 'Gmail address is required.',
              pattern: {
                value: /^[^\s@]+@gmail\.com$/i,
                message: 'Please enter a valid Gmail address.',
              },
            })}
          />

          {errors.email && (
            <p className="mt-1 text-sm text-red-600">
              {errors.email.message}
            </p>
          )}
        </div>

        {/* Password */}
        <div>
          <div className="mb-1 flex items-center justify-between gap-3">
            <label
              htmlFor="password"
              className="block text-sm font-medium"
            >
              Password
            </label>

            <Link
              to="/forgot-password"
              className="text-sm font-medium text-blue-600 hover:underline"
            >
              Forgot password?
            </Link>
          </div>

          <div className="relative">
            <input
              id="password"
              type={showPassword ? 'text' : 'password'}
              autoComplete="current-password"
              placeholder="Enter your password"
              className="w-full rounded-lg border px-4 py-3 pr-12 outline-none focus:ring-2 focus:ring-blue-500"
              {...register('password', {
                required: 'Password is required.',
              })}
            />

            <button
              type="button"
              onClick={() => setShowPassword((current) => !current)}
              aria-label={showPassword ? 'Hide password' : 'Show password'}
              aria-pressed={showPassword}
              className="absolute right-3 top-1/2 -translate-y-1/2 opacity-70 hover:opacity-100"
            >
              {showPassword ? (
                <EyeOff size={19} />
              ) : (
                <Eye size={19} />
              )}
            </button>
          </div>

          {errors.password && (
            <p className="mt-1 text-sm text-red-600">
              {errors.password.message}
            </p>
          )}
        </div>

        {/* Submit */}
        <button
          type="submit"
          disabled={submitting}
          className="flex w-full items-center justify-center gap-2 rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-60"
        >
          {submitting ? 'Logging in...' : 'Log in'}

          {!submitting && <ArrowRight size={18} />}
        </button>

        <p className="text-center text-xs opacity-70">
          Use the Gmail address and password associated with your verified account.
        </p>
      </form>
    </AuthShell>
  )
}
