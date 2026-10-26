import { Link } from 'react-router-dom'

export default function NotFoundPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-gray-50 px-4 text-center">
      <h1 className="text-4xl font-extrabold text-brand-600">404</h1>
      <p className="text-gray-600">We couldn't find that page.</p>
      <Link to="/" className="btn-primary mt-2">Go home</Link>
    </div>
  )
}
