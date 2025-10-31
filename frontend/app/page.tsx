'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { CalendarIcon, EnvelopeIcon, SparklesIcon } from '@heroicons/react/24/outline'

export default function HomePage() {
  const router = useRouter()
  const [isLoading, setIsLoading] = useState(false)

  const handleGetStarted = async () => {
    setIsLoading(true)
    try {
      // Start Google OAuth flow
      const response = await fetch(`${process.env.NEXT_PUBLIC_API_URL}/auth/google/start`)
      const data = await response.json()
      
      if (data.authorization_url) {
        window.location.href = data.authorization_url
      }
    } catch (error) {
      console.error('Error starting authentication:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-primary-100">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div className="flex items-center">
              <SparklesIcon className="h-8 w-8 text-primary-600" />
              <span className="ml-2 text-xl font-bold text-gray-900">Smart Interview Prep</span>
            </div>
            <button
              onClick={handleGetStarted}
              disabled={isLoading}
              className="btn-primary disabled:opacity-50"
            >
              {isLoading ? 'Connecting...' : 'Get Started'}
            </button>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="text-center">
          <h1 className="text-4xl md:text-6xl font-bold text-gray-900 mb-6">
            AI-Powered Interview
            <span className="text-primary-600"> Preparation</span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-3xl mx-auto">
            Automatically detect interviews from Gmail and Calendar, generate personalized prep materials, 
            and schedule focused study sessions with AI assistance.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center mb-16">
            <button
              onClick={handleGetStarted}
              disabled={isLoading}
              className="btn-primary text-lg px-8 py-3 disabled:opacity-50"
            >
              {isLoading ? 'Connecting...' : 'Start Preparing'}
            </button>
            <button className="btn-secondary text-lg px-8 py-3">
              Learn More
            </button>
          </div>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          <div className="card text-center">
            <EnvelopeIcon className="h-12 w-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">Smart Detection</h3>
            <p className="text-gray-600">
              Automatically scan Gmail and Calendar for interview invitations and recruiter emails.
            </p>
          </div>
          
          <div className="card text-center">
            <SparklesIcon className="h-12 w-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">AI-Powered Prep</h3>
            <p className="text-gray-600">
              Generate personalized question sets, study plans, and company briefs using OpenAI.
            </p>
          </div>
          
          <div className="card text-center">
            <CalendarIcon className="h-12 w-12 text-primary-600 mx-auto mb-4" />
            <h3 className="text-xl font-semibold mb-2">Smart Scheduling</h3>
            <p className="text-gray-600">
              Automatically suggest and schedule prep blocks in your Google Calendar.
            </p>
          </div>
        </div>

        {/* How it Works */}
        <div className="bg-white rounded-lg shadow-lg p-8">
          <h2 className="text-3xl font-bold text-center mb-8">How It Works</h2>
          <div className="grid md:grid-cols-4 gap-6">
            <div className="text-center">
              <div className="bg-primary-100 rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-4">
                <span className="text-primary-600 font-bold text-lg">1</span>
              </div>
              <h4 className="font-semibold mb-2">Connect Accounts</h4>
              <p className="text-sm text-gray-600">Link your Gmail and Google Calendar accounts</p>
            </div>
            
            <div className="text-center">
              <div className="bg-primary-100 rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-4">
                <span className="text-primary-600 font-bold text-lg">2</span>
              </div>
              <h4 className="font-semibold mb-2">Auto-Detection</h4>
              <p className="text-sm text-gray-600">We scan for interview emails and calendar events</p>
            </div>
            
            <div className="text-center">
              <div className="bg-primary-100 rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-4">
                <span className="text-primary-600 font-bold text-lg">3</span>
              </div>
              <h4 className="font-semibold mb-2">AI Prep Generation</h4>
              <p className="text-sm text-gray-600">Get personalized questions and study materials</p>
            </div>
            
            <div className="text-center">
              <div className="bg-primary-100 rounded-full w-12 h-12 flex items-center justify-center mx-auto mb-4">
                <span className="text-primary-600 font-bold text-lg">4</span>
              </div>
              <h4 className="font-semibold mb-2">Smart Scheduling</h4>
              <p className="text-sm text-gray-600">Automatically schedule prep sessions</p>
            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-8 mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p>&copy; 2025 Smart Interview Prep. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}
