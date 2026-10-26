
import { useEffect, useState } from 'react'
import api from '../../api/axios'
import LoadingSpinner from '../../components/LoadingSpinner'
import EmptyState from '../../components/EmptyState'
import OpportunityCard from '../../components/OpportunityCard'

const PAGE_SIZE = 9

export default function OpportunitiesPage() {
  const [opportunities, setOpportunities] = useState(null)

  const [filters, setFilters] = useState({
    search: '',
    opportunity_type: '',
    work_mode: '',
    location: '',
  })

  const [appliedFilters, setAppliedFilters] = useState({
    search: '',
    opportunity_type: '',
    work_mode: '',
    location: '',
  })

  const [page, setPage] = useState(1)
  const [error, setError] = useState('')
  const [retryCount, setRetryCount] = useState(0)

  useEffect(() => {
    let cancelled = false

    const loadOpportunities = async () => {
      setOpportunities(null)
      setError('')

      try {
        const params = {
          page,
          limit: PAGE_SIZE,
        }

        Object.entries(appliedFilters).forEach(([key, value]) => {
          const cleanedValue = value.trim()

          if (cleanedValue) {
            params[key] = cleanedValue
          }
        })

        const response = await api.get('/opportunities', { params })

        if (cancelled) return

        const data = response.data

        // Support either a direct array or a paginated response.
        const results = Array.isArray(data)
          ? data
          : data?.items ??
            data?.results ??
            data?.opportunities ??
            []

        setOpportunities(results)
      } catch (err) {
        if (cancelled) return

        const detail = err.response?.data?.detail

        setError(
          typeof detail === 'string'
            ? detail
            : 'Could not load opportunities. Please try again.'
        )
        setOpportunities([])
      }
    }

    loadOpportunities()

    return () => {
      cancelled = true
    }
  }, [page, appliedFilters, retryCount])

  const updateFilter = (event) => {
    const { name, value } = event.target

    setFilters((previous) => ({
      ...previous,
      [name]: value,
    }))
  }

  const applyFilters = (event) => {
    event.preventDefault()

    setPage(1)
    setAppliedFilters({ ...filters })
  }

  const clearFilters = () => {
    const emptyFilters = {
      search: '',
      opportunity_type: '',
      work_mode: '',
      location: '',
    }

    setFilters(emptyFilters)
    setAppliedFilters(emptyFilters)
    setPage(1)
  }

  const retryLoading = () => {
    setError('')
    setOpportunities(null)
    setRetryCount((count) => count + 1)
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="page-title">Opportunities</h1>
        <p className="page-sub">
          Browse internships and full-time roles, with your personal match
          score.
        </p>
      </div>

      {/* FILTERS */}
      <form
        onSubmit={applyFilters}
        className="card grid gap-3 p-5 sm:grid-cols-2 lg:grid-cols-5"
      >
        <input
          className="input-field"
          name="search"
          placeholder="Search title…"
          value={filters.search}
          onChange={updateFilter}
        />

        <select
          className="input-field"
          name="opportunity_type"
          value={filters.opportunity_type}
          onChange={updateFilter}
        >
          <option value="">Any type</option>
          <option value="internship">Internship</option>
          <option value="full_time">Full-time</option>
        </select>

        <select
          className="input-field"
          name="work_mode"
          value={filters.work_mode}
          onChange={updateFilter}
        >
          <option value="">Any work mode</option>
          <option value="remote">Remote</option>
          <option value="hybrid">Hybrid</option>
          <option value="onsite">Onsite</option>
        </select>

        <input
          className="input-field"
          name="location"
          placeholder="Location…"
          value={filters.location}
          onChange={updateFilter}
        />

        <div className="flex gap-2">
          <button className="btn-primary flex-1" type="submit">
            Apply filters
          </button>

          <button
            className="btn-secondary"
            type="button"
            onClick={clearFilters}
          >
            Clear
          </button>
        </div>
      </form>

      {/* LOADING */}
      {opportunities === null ? (
        <LoadingSpinner />
      ) : error ? (
        /* ERROR AND RETRY */
        <div className="card space-y-3 p-5">
          <p className="text-red-600">{error}</p>

          <button
            className="btn-primary"
            type="button"
            onClick={retryLoading}
          >
            Retry
          </button>
        </div>
      ) : opportunities.length === 0 ? (
        /* EMPTY STATE */
        <EmptyState
          title="No opportunities found"
          description="Try clearing your filters or check again later."
        />
      ) : (
        /* OPPORTUNITY RESULTS */
        <>
          <div className="flex items-center justify-between">
            <p className="text-sm text-gray-500">
              Showing {opportunities.length} opportunities on this page
            </p>

            <p className="text-sm text-gray-500">
              Page {page}
            </p>
          </div>

          <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
            {opportunities.map((opportunity) => (
              <OpportunityCard
                key={opportunity.id}
                opportunity={opportunity}
              />
            ))}
          </div>

          {/* PAGINATION */}
          <div className="flex justify-center gap-3">
            <button
              className="btn-secondary"
              type="button"
              disabled={page === 1}
              onClick={() =>
                setPage((current) => Math.max(1, current - 1))
              }
            >
              Previous
            </button>

            <span className="flex items-center text-sm text-gray-500">
              Page {page}
            </span>

            <button
              className="btn-secondary"
              type="button"
              disabled={opportunities.length < PAGE_SIZE}
              onClick={() => setPage((current) => current + 1)}
            >
              Next
            </button>
          </div>
        </>
      )}
    </div>
  )
}
