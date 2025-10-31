#!/bin/bash

# Start development environment
echo "🚀 Starting Smart Interview Prep development environment..."

# Start Redis in background
echo "📦 Starting Redis..."
redis-server --daemonize yes

# Start PostgreSQL (if not already running)
echo "🗄️ Starting PostgreSQL..."
pg_ctl start -D /usr/local/var/postgres 2>/dev/null || echo "PostgreSQL might already be running"

# Start Backend
echo "🔧 Starting backend..."
cd backend
source venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start Frontend
echo "🔧 Starting frontend..."
cd ../frontend
npm run dev &
FRONTEND_PID=$!

echo "✅ Development environment started!"
echo "🌐 Frontend: http://localhost:3000"
echo "🔧 Backend: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop all services"

# Wait for user to stop
wait

# Cleanup
echo "🛑 Stopping services..."
kill $BACKEND_PID $FRONTEND_PID 2>/dev/null
redis-cli shutdown 2>/dev/null
echo "✅ All services stopped."
