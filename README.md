# Smart Interview Prep

AI-powered tool that detects interviews from Gmail/Calendar, generates personalized prep materials, and auto-schedules study sessions.

> _Note: This update verifies that local changes sync correctly with the GitHub remote._

## 🚀 Features

- **Smart Detection**: Automatically scan Gmail and Google Calendar for interview invitations
- **AI-Powered Prep**: Generate personalized question sets, study plans, and company briefs using OpenAI
- **Smart Scheduling**: Automatically suggest and schedule prep blocks in Google Calendar
- **Progress Tracking**: Monitor readiness scores and completed prep sessions
- **Privacy-First**: Secure OAuth integration with minimal required permissions

## 🏗️ Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with Python 3.11+
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: Google OAuth 2.0
- **APIs**: Gmail API, Google Calendar API, OpenAI API
- **Background Jobs**: Celery with Redis

### Frontend (Next.js)
- **Framework**: Next.js 14 with React 18
- **Styling**: Tailwind CSS
- **UI Components**: Headless UI, Heroicons
- **State Management**: React Hooks

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| Frontend | React.js / Next.js | UI and user dashboard |
| Backend | Python (FastAPI) | API, logic, and integrations |
| Database | PostgreSQL | Store users, interviews, and prep data |
| External APIs | Gmail, Google Calendar, OpenAI | Email parsing, scheduling, and AI content generation |
| Auth | Google OAuth 2.0 | Secure login and API access |
| Deployment | Vercel, Render/Fly.io, Supabase | Hosting and database |
| Background Jobs | Celery + Redis | Handle email sync and AI generation asynchronously |

## 📋 Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Google Cloud Console account
- OpenAI API key

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/smart-interview-prep.git
cd smart-interview-prep
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp env.example .env
# Edit .env with your actual values

# Set up database
createdb smart_interview_prep
alembic upgrade head

# Run the backend
uvicorn app.main:app --reload
```

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Set up environment variables
cp .env.example .env.local
# Edit .env.local with your actual values

# Run the frontend
npm run dev
```

### 4. Google Cloud Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API and Google Calendar API
4. Create OAuth 2.0 credentials
5. Add authorized redirect URIs:
   - `http://localhost:8000/auth/google/callback` (development)
   - `https://your-domain.com/auth/google/callback` (production)

### 5. OpenAI Setup

1. Get API key from [OpenAI Platform](https://platform.openai.com/)
2. Add to your `.env` file

## 🔧 Environment Variables

### Backend (.env)

```env
# Database
DATABASE_URL=postgresql://user:password@localhost/smart_interview_prep

# Google OAuth
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
GOOGLE_REDIRECT_URI=http://localhost:8000/auth/google/callback

# OpenAI
OPENAI_API_KEY=your_openai_api_key

# Encryption
ENCRYPTION_KEY=your_encryption_key_here

# Redis (for Celery)
REDIS_URL=redis://localhost:6379/0

# Environment
ENVIRONMENT=development
```

### Frontend (.env.local)

```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📊 Database Schema

### Users Table
- `id`, `email`, `name`, `timezone`
- `google_access_token` (encrypted), `google_refresh_token` (encrypted)
- `created_at`

### Interviews Table
- `id`, `user_id`, `company`, `role`, `interview_type`
- `interview_date_time`, `location`, `source`, `status`
- `created_at`

### PrepKits Table
- `id`, `interview_id`, `question_set` (JSON)
- `company_brief`, `study_plan`, `created_at`

### PrepBlocks Table
- `id`, `interview_id`, `start_time`, `end_time`
- `calendar_event_id`, `status`, `created_at`

### Metrics Table
- `id`, `user_id`, `interview_id`
- `readiness_score`, `sessions_completed`, `last_updated`

## 🔌 API Endpoints

### Authentication
- `GET /auth/google/start` - Start OAuth flow
- `GET /auth/google/callback` - Handle OAuth redirect
- `GET /auth/me` - Get current user
- `DELETE /auth/me` - Delete user data

### Interviews
- `GET /interviews` - List all interviews
- `GET /interviews/{id}` - Get interview details
- `POST /interviews/{id}/prep` - Generate prep materials
- `GET /interviews/{id}/prep` - Get prep materials
- `POST /interviews/{id}/blocks/suggest` - Suggest prep blocks
- `POST /interviews/{id}/blocks/schedule` - Schedule prep block
- `GET /interviews/{id}/blocks` - Get prep blocks

### Sync
- `POST /sync/gmail` - Sync Gmail for interviews
- `POST /sync/calendar` - Sync Calendar for interviews
- `POST /sync/all` - Sync both Gmail and Calendar

### Metrics
- `GET /metrics` - Get user metrics
- `GET /metrics/dashboard/{user_id}` - Get dashboard data
- `POST /metrics` - Create/update metrics

## 🚀 Deployment

### Backend (Render/Fly.io)

```bash
# Using Docker
docker build -t smart-interview-prep-backend .
docker run -p 8000:8000 smart-interview-prep-backend

# Using Render
# Connect your GitHub repo and deploy automatically
```

### Frontend (Vercel)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# Set environment variables
vercel env add NEXT_PUBLIC_API_URL
```

### Database (Supabase)

1. Create a new Supabase project
2. Get the connection string
3. Update `DATABASE_URL` in your environment variables

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

## 📈 Monitoring

- **Health Check**: `GET /health`
- **Metrics**: Built-in FastAPI metrics
- **Logging**: Structured logging with Python logging

## 🔒 Security

- **OAuth Scopes**: Minimal required permissions
- **Token Encryption**: All tokens encrypted at rest
- **Data Privacy**: GDPR-compliant data deletion
- **HTTPS**: All production traffic encrypted

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see [LICENSE](LICENSE) file for details.

## 🆘 Support

- **Documentation**: [Project Wiki](https://github.com/your-username/smart-interview-prep/wiki)
- **Issues**: [GitHub Issues](https://github.com/your-username/smart-interview-prep/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/smart-interview-prep/discussions)

## 🗺️ Roadmap

- [ ] Resume/job description parser
- [ ] Mock interview practice
- [ ] Voice interview feedback
- [ ] Chrome extension
- [ ] Slack/Discord notifications
- [ ] Mobile app

---

**Built with ❤️ by Benjamin Karanja**