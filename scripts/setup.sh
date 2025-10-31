#!/bin/bash

# Smart Interview Prep Setup Script
echo "🚀 Setting up Smart Interview Prep..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    exit 1
fi

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is required but not installed."
    exit 1
fi

# Check if PostgreSQL is installed
if ! command -v psql &> /dev/null; then
    echo "❌ PostgreSQL is required but not installed."
    exit 1
fi

# Check if Redis is installed
if ! command -v redis-server &> /dev/null; then
    echo "❌ Redis is required but not installed."
    exit 1
fi

echo "✅ All prerequisites are installed."

# Setup Backend
echo "🔧 Setting up backend..."
cd backend

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    cp env.example .env
    echo "📝 Created .env file. Please update it with your actual values."
fi

# Setup database
echo "🗄️ Setting up database..."
createdb smart_interview_prep 2>/dev/null || echo "Database might already exist"

# Run migrations
alembic upgrade head

cd ..

# Setup Frontend
echo "🔧 Setting up frontend..."
cd frontend

# Install dependencies
npm install

# Create .env.local file if it doesn't exist
if [ ! -f .env.local ]; then
    echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local
    echo "📝 Created .env.local file."
fi

cd ..

echo "✅ Setup complete!"
echo ""
echo "📋 Next steps:"
echo "1. Update backend/.env with your Google OAuth credentials and OpenAI API key"
echo "2. Update frontend/.env.local with your API URL"
echo "3. Start the backend: cd backend && source venv/bin/activate && uvicorn app.main:app --reload"
echo "4. Start the frontend: cd frontend && npm run dev"
echo "5. Visit http://localhost:3000 to see the application"
echo ""
echo "🔗 Don't forget to:"
echo "- Set up Google Cloud Console with Gmail and Calendar APIs"
echo "- Get your OpenAI API key"
echo "- Configure OAuth redirect URIs"
