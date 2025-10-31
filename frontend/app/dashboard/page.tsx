'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { 
  CalendarIcon, 
  ClockIcon, 
  BuildingOfficeIcon,
  SparklesIcon,
  PlusIcon
} from '@heroicons/react/24/outline'
import { format } from 'date-fns'
import toast from 'react-hot-toast'

interface Interview {
  id: number
  company: string
  role: string
  interview_type: string
  interview_date_time: string
  location?: string
  status: string
}

interface DashboardData {
  total_interviews: number
  upcoming_interviews: number
  completed_interviews: number
  average_readiness: number
  total_prep_sessions: number
  interviews: Interview[]
}

export default function DashboardPage() {
  const router = useRouter()
  const [dashboardData, setDashboardData] = useState<DashboardData | null>(null)
  const [isLoading, setIsLoading] = useState(true)
  const [isSyncing, setIsSyncing] = useState(false)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/metrics/dashboard/1`)
      const data = await response.json()
      setDashboardData(data)
    } catch (error) {
      console.error('Error fetching dashboard data:', error)
      toast.error('Failed to load dashboard data')
    } finally {
      setIsLoading(false)
    }
  }

  const handleSync = async () => {
    setIsSyncing(true)
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/sync/all`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ user_id: 1 })
      })
      
      if (response.ok) {
        toast.success('Sync completed successfully!')
        fetchDashboardData() // Refresh data
      } else {
        toast.error('Sync failed')
      }
    } catch (error) {
      console.error('Error syncing:', error)
      toast.error('Sync failed')
    } finally {
      setIsSyncing(false)
    }
  }

  const getInterviewTypeColor = (type: string) => {
    switch (type) {
      case 'technical':
        return 'bg-blue-100 text-blue-800'
      case 'behavioral':
        return 'bg-green-100 text-green-800'
      case 'system_design':
        return 'bg-purple-100 text-purple-800'
      case 'recruiter_screen':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <SparklesIcon className="h-8 w-8 text-primary-600" />
              <span className="ml-2 text-xl font-bold text-gray-900">Smart Interview Prep</span>
            </div>
            <div className="flex gap-4">
              <button
                onClick={handleSync}
                disabled={isSyncing}
                className="btn-secondary disabled:opacity-50"
              >
                {isSyncing ? 'Syncing...' : 'Sync Now'}
              </button>
              <button className="btn-primary">
                Settings
              </button>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="card">
            <div className="flex items-center">
              <BuildingOfficeIcon className="h-8 w-8 text-primary-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Total Interviews</p>
                <p className="text-2xl font-bold text-gray-900">{dashboardData?.total_interviews || 0}</p>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="flex items-center">
              <CalendarIcon className="h-8 w-8 text-green-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Upcoming</p>
                <p className="text-2xl font-bold text-gray-900">{dashboardData?.upcoming_interviews || 0}</p>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="flex items-center">
              <ClockIcon className="h-8 w-8 text-blue-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Prep Sessions</p>
                <p className="text-2xl font-bold text-gray-900">{dashboardData?.total_prep_sessions || 0}</p>
              </div>
            </div>
          </div>
          
          <div className="card">
            <div className="flex items-center">
              <SparklesIcon className="h-8 w-8 text-purple-600" />
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">Readiness</p>
                <p className="text-2xl font-bold text-gray-900">
                  {Math.round((dashboardData?.average_readiness || 0) * 100)}%
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* Interviews Section */}
        <div className="bg-white rounded-lg shadow-md">
          <div className="px-6 py-4 border-b border-gray-200">
            <div className="flex justify-between items-center">
              <h2 className="text-xl font-semibold text-gray-900">Upcoming Interviews</h2>
              <button className="btn-primary flex items-center">
                <PlusIcon className="h-4 w-4 mr-2" />
                Add Interview
              </button>
            </div>
          </div>
          
          <div className="divide-y divide-gray-200">
            {dashboardData?.interviews?.length === 0 ? (
              <div className="px-6 py-12 text-center">
                <CalendarIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">No interviews found</h3>
                <p className="text-gray-600 mb-4">
                  Connect your Gmail and Calendar to automatically detect interviews.
                </p>
                <button
                  onClick={handleSync}
                  className="btn-primary"
                >
                  Sync Now
                </button>
              </div>
            ) : (
              dashboardData?.interviews?.map((interview) => (
                <div key={interview.id} className="px-6 py-4 hover:bg-gray-50">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center">
                      <div className="flex-shrink-0">
                        <div className="h-10 w-10 bg-primary-100 rounded-full flex items-center justify-center">
                          <BuildingOfficeIcon className="h-5 w-5 text-primary-600" />
                        </div>
                      </div>
                      <div className="ml-4">
                        <div className="flex items-center">
                          <h3 className="text-lg font-medium text-gray-900">
                            {interview.company}
                          </h3>
                          <span className={`ml-2 px-2 py-1 text-xs font-medium rounded-full ${getInterviewTypeColor(interview.interview_type)}`}>
                            {interview.interview_type.replace('_', ' ')}
                          </span>
                        </div>
                        <p className="text-sm text-gray-600">{interview.role}</p>
                        <p className="text-sm text-gray-500">
                          {format(new Date(interview.interview_date_time), 'MMM d, yyyy h:mm a')}
                        </p>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2">
                      <button
                        onClick={() => router.push(`/interview/${interview.id}`)}
                        className="btn-secondary text-sm"
                      >
                        View Prep
                      </button>
                      <button className="btn-primary text-sm">
                        Schedule Prep
                      </button>
                    </div>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </main>
    </div>
  )
}
