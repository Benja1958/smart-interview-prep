'use client'

import { useState, useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { 
  ArrowLeftIcon,
  CalendarIcon,
  ClockIcon,
  BuildingOfficeIcon,
  SparklesIcon,
  PlayIcon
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

interface PrepKit {
  id: number
  question_set: any
  company_brief: string
  study_plan: string
}

interface PrepBlock {
  id: number
  start_time: string
  end_time: string
  status: string
}

export default function InterviewPage({ params }: { params: { id: string } }) {
  const router = useRouter()
  const [interview, setInterview] = useState<Interview | null>(null)
  const [prepKit, setPrepKit] = useState<PrepKit | null>(null)
  const [prepBlocks, setPrepBlocks] = useState<PrepBlock[]>([])
  const [isLoading, setIsLoading] = useState(true)
  const [isGeneratingPrep, setIsGeneratingPrep] = useState(false)
  const [isScheduling, setIsScheduling] = useState(false)

  useEffect(() => {
    fetchInterviewData()
  }, [params.id])

  const fetchInterviewData = async () => {
    try {
      // Fetch interview details
      const interviewResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/interviews/${params.id}`)
      const interviewData = await interviewResponse.json()
      setInterview(interviewData)

      // Fetch prep kit
      try {
        const prepResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/interviews/${params.id}/prep`)
        const prepData = await prepResponse.json()
        setPrepKit(prepData)
      } catch (error) {
        // Prep kit doesn't exist yet
        console.log('No prep kit found')
      }

      // Fetch prep blocks
      const blocksResponse = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/interviews/${params.id}/blocks`)
      const blocksData = await blocksResponse.json()
      setPrepBlocks(blocksData)

    } catch (error) {
      console.error('Error fetching interview data:', error)
      toast.error('Failed to load interview data')
    } finally {
      setIsLoading(false)
    }
  }

  const handleGeneratePrep = async () => {
    setIsGeneratingPrep(true)
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/interviews/${params.id}/prep`, {
        method: 'POST'
      })
      
      if (response.ok) {
        const prepData = await response.json()
        setPrepKit(prepData)
        toast.success('Prep materials generated successfully!')
      } else {
        toast.error('Failed to generate prep materials')
      }
    } catch (error) {
      console.error('Error generating prep:', error)
      toast.error('Failed to generate prep materials')
    } finally {
      setIsGeneratingPrep(false)
    }
  }

  const handleSuggestPrepBlocks = async () => {
    setIsScheduling(true)
    try {
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/interviews/${params.id}/blocks/suggest`, {
        method: 'POST'
      })
      
      if (response.ok) {
        const suggestions = await response.json()
        toast.success(`Found ${suggestions.length} suggested prep blocks!`)
        // In a real app, you'd show these suggestions to the user
      } else {
        toast.error('Failed to get prep suggestions')
      }
    } catch (error) {
      console.error('Error getting prep suggestions:', error)
      toast.error('Failed to get prep suggestions')
    } finally {
      setIsScheduling(false)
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
          <p className="mt-4 text-gray-600">Loading interview details...</p>
        </div>
      </div>
    )
  }

  if (!interview) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold text-gray-900 mb-4">Interview not found</h1>
          <button
            onClick={() => router.push('/dashboard')}
            className="btn-primary"
          >
            Back to Dashboard
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex items-center py-6">
            <button
              onClick={() => router.push('/dashboard')}
              className="flex items-center text-gray-600 hover:text-gray-900 mr-4"
            >
              <ArrowLeftIcon className="h-5 w-5 mr-2" />
              Back
            </button>
            <div className="flex items-center">
              <BuildingOfficeIcon className="h-8 w-8 text-primary-600 mr-3" />
              <div>
                <h1 className="text-xl font-bold text-gray-900">{interview.company}</h1>
                <p className="text-sm text-gray-600">{interview.role}</p>
              </div>
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="grid lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Interview Details */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900">Interview Details</h2>
                <span className={`px-3 py-1 text-sm font-medium rounded-full ${getInterviewTypeColor(interview.interview_type)}`}>
                  {interview.interview_type.replace('_', ' ')}
                </span>
              </div>
              
              <div className="grid md:grid-cols-2 gap-4">
                <div className="flex items-center">
                  <CalendarIcon className="h-5 w-5 text-gray-400 mr-3" />
                  <div>
                    <p className="text-sm font-medium text-gray-600">Date & Time</p>
                    <p className="text-gray-900">
                      {format(new Date(interview.interview_date_time), 'MMM d, yyyy h:mm a')}
                    </p>
                  </div>
                </div>
                
                {interview.location && (
                  <div className="flex items-center">
                    <ClockIcon className="h-5 w-5 text-gray-400 mr-3" />
                    <div>
                      <p className="text-sm font-medium text-gray-600">Location</p>
                      <p className="text-gray-900">{interview.location}</p>
                    </div>
                  </div>
                )}
              </div>
            </div>

            {/* Prep Materials */}
            <div className="card">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-xl font-semibold text-gray-900">Prep Materials</h2>
                {!prepKit && (
                  <button
                    onClick={handleGeneratePrep}
                    disabled={isGeneratingPrep}
                    className="btn-primary disabled:opacity-50"
                  >
                    {isGeneratingPrep ? 'Generating...' : 'Generate Prep'}
                  </button>
                )}
              </div>
              
              {prepKit ? (
                <div className="space-y-4">
                  {prepKit.company_brief && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">Company Brief</h3>
                      <div className="bg-gray-50 rounded-lg p-4">
                        <p className="text-gray-700 whitespace-pre-wrap">{prepKit.company_brief}</p>
                      </div>
                    </div>
                  )}
                  
                  {prepKit.study_plan && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">Study Plan</h3>
                      <div className="bg-gray-50 rounded-lg p-4">
                        <p className="text-gray-700 whitespace-pre-wrap">{prepKit.study_plan}</p>
                      </div>
                    </div>
                  )}
                  
                  {prepKit.question_set && prepKit.question_set.questions && (
                    <div>
                      <h3 className="font-medium text-gray-900 mb-2">Practice Questions</h3>
                      <div className="space-y-3">
                        {prepKit.question_set.questions.slice(0, 3).map((question: any, index: number) => (
                          <div key={index} className="bg-gray-50 rounded-lg p-4">
                            <h4 className="font-medium text-gray-900 mb-2">{question.title || question.question}</h4>
                            <p className="text-gray-700 text-sm">{question.description}</p>
                            {question.difficulty && (
                              <span className={`inline-block mt-2 px-2 py-1 text-xs font-medium rounded ${
                                question.difficulty === 'easy' ? 'bg-green-100 text-green-800' :
                                question.difficulty === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                                'bg-red-100 text-red-800'
                              }`}>
                                {question.difficulty}
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              ) : (
                <div className="text-center py-8">
                  <SparklesIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <h3 className="text-lg font-medium text-gray-900 mb-2">No prep materials yet</h3>
                  <p className="text-gray-600 mb-4">
                    Generate personalized prep materials for this interview.
                  </p>
                  <button
                    onClick={handleGeneratePrep}
                    disabled={isGeneratingPrep}
                    className="btn-primary disabled:opacity-50"
                  >
                    {isGeneratingPrep ? 'Generating...' : 'Generate Prep Materials'}
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Prep Scheduling */}
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Prep Scheduling</h3>
              
              <div className="space-y-3">
                <button
                  onClick={handleSuggestPrepBlocks}
                  disabled={isScheduling}
                  className="w-full btn-primary disabled:opacity-50"
                >
                  {isScheduling ? 'Finding Suggestions...' : 'Suggest Prep Blocks'}
                </button>
                
                <button className="w-full btn-secondary">
                  Schedule Custom Block
                </button>
              </div>
              
              {prepBlocks.length > 0 && (
                <div className="mt-4">
                  <h4 className="font-medium text-gray-900 mb-2">Scheduled Prep Blocks</h4>
                  <div className="space-y-2">
                    {prepBlocks.map((block) => (
                      <div key={block.id} className="bg-gray-50 rounded-lg p-3">
                        <div className="flex items-center justify-between">
                          <div>
                            <p className="text-sm font-medium text-gray-900">
                              {format(new Date(block.start_time), 'MMM d, h:mm a')}
                            </p>
                            <p className="text-xs text-gray-600">
                              {format(new Date(block.end_time), 'h:mm a')}
                            </p>
                          </div>
                          <span className={`px-2 py-1 text-xs font-medium rounded ${
                            block.status === 'completed' ? 'bg-green-100 text-green-800' :
                            block.status === 'cancelled' ? 'bg-red-100 text-red-800' :
                            'bg-blue-100 text-blue-800'
                          }`}>
                            {block.status}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>

            {/* Quick Actions */}
            <div className="card">
              <h3 className="font-semibold text-gray-900 mb-4">Quick Actions</h3>
              
              <div className="space-y-2">
                <button className="w-full btn-secondary text-left flex items-center">
                  <PlayIcon className="h-4 w-4 mr-2" />
                  Start Practice Session
                </button>
                
                <button className="w-full btn-secondary text-left flex items-center">
                  <CalendarIcon className="h-4 w-4 mr-2" />
                  Add to Calendar
                </button>
                
                <button className="w-full btn-secondary text-left flex items-center">
                  <SparklesIcon className="h-4 w-4 mr-2" />
                  Regenerate Prep
                </button>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  )
}
