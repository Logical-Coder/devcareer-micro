# 🚀 DevElevate – Career Growth Platform for Developers

> **Interview Preparation + Career Growth Platform** built for **10 Lakh+ users** using Django, React, PostgreSQL, Redis, and Celery with a Microservices-ready architecture.

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-5.1+-092E20?logo=django&logoColor=white)
![React](https://img.shields.io/badge/React-18+-61DAFB?logo=react&logoColor=black)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-336791?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

---

## 📋 Table of Contents

- [Product Vision](#-product-vision)
- [Architecture](#-architecture)
- [Tech Stack](#-tech-stack)
- [Microservices Breakdown](#-microservices-breakdown)
- [Database Schema](#-database-schema)
- [API Endpoints](#-api-endpoints)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [Docker Setup](#-docker-setup)
- [Seed Data](#-seed-data)
- [Scaling Strategy](#-scaling-strategy)
- [Performance Optimizations](#-performance-optimizations)
- [Security](#-security)
- [Monetization](#-monetization)
- [Feature Roadmap](#-feature-roadmap)
- [Contributing](#-contributing)

---

## 🎯 Product Vision

**DevElevate** is a comprehensive career growth platform designed specifically for developers at all stages of their career.

### Core Features
| Feature | Description |
|---------|-------------|
| 📚 **Structured Roadmaps** | Week-by-week learning paths for Full Stack, DSA, System Design |
| 🧠 **Interview Practice** | MCQs, Coding Problems, System Design questions |
| ⏱ **Timed Tests** | Mock tests with auto-scoring and detailed results |
| 🎯 **Company-Specific Prep** | Questions tagged by Google, Amazon, Meta, etc. |
| 🎥 **Mock Interviews** | Book 1-on-1 sessions with industry mentors |
| 📊 **Progress Tracking** | Streaks, leaderboards, performance analytics |
| 📄 **Resume Review** | Upload and get AI-powered feedback (Phase 3) |
| 💳 **Subscription Model** | Free + Premium tiers (₹299–₹999/month) |

### Target Users
- 🎓 College students preparing for placements
- 👨‍💻 0–5 year developers targeting better roles
- 🔄 Career switchers entering tech
- 🏢 Senior engineers preparing for FAANG interviews

---

## 🏗 Architecture

### High-Level Architecture Diagram

```
┌─────────────────────────────────────────────────────────┐
│                    React Frontend (Vite)                  │
│              http://localhost:5173                        │
└──────────────────────┬──────────────────────────────────┘
                       │ REST API calls
                       ▼
┌─────────────────────────────────────────────────────────┐
│              Django API Gateway (:8000)                   │
│         /api/v1/{service}/...                             │
│  ┌──────────────────────────────────────────────────┐   │
│  │  CORS → Auth (JWT) → Throttle → Route → View    │   │
│  └──────────────────────────────────────────────────┘   │
└──────┬────┬────┬────┬────┬────┬────┬────────────────────┘
       │    │    │    │    │    │    │
   ┌───┘    │    │    │    │    │    └───┐
   ▼        ▼    ▼    ▼    ▼    ▼        ▼
┌──────┐ ┌────┐ ┌───────┐ ┌────────┐ ┌──────────┐
│ Auth │ │User│ │Content│ │Practice│ │Interviews│
│  App │ │ App│ │  App  │ │  App   │ │   App    │
└──┬───┘ └─┬──┘ └──┬────┘ └───┬────┘ └────┬─────┘
   │       │       │           │            │
   └───────┴───────┴─────┬─────┴────────────┘
                         ▼
              ┌─────────────────────┐
              │   PostgreSQL 15     │
              │   (Single DB now,   │
              │    Split at scale)  │
              └─────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         ▼                               ▼
┌─────────────────┐           ┌─────────────────┐
│   Redis 7       │           │   Celery Workers │
│  Cache + Broker │           │  (Async Tasks)   │
└─────────────────┘           └─────────────────┘
```

### Architecture Strategy

| Phase | Users | Architecture | Database |
|-------|-------|-------------|----------|
| MVP | 0–10K | Modular Monolith | Single PostgreSQL |
| Growth | 10K–50K | Modular Monolith + Caching | Read Replicas |
| Scale | 50K–1L | Start splitting services | Separate DBs |
| Enterprise | 1L–10L+ | Full Microservices | Sharding + Replicas |

> **Current State**: Modular Monolith with clean service boundaries — ready to split into independent microservices when needed.

---

## 🛠 Tech Stack

### Backend
| Technology | Purpose | Version |
|-----------|---------|---------|
| **Python** | Core language | 3.11+ |
| **Django** | Web framework | 5.1+ |
| **Django REST Framework** | API layer | 3.15+ |
| **SimpleJWT** | JWT authentication | 5.3+ |
| **PostgreSQL** | Primary database | 15 |
| **Redis** | Caching + message broker | 7 |
| **Celery** | Async task processing | 5.4+ |
| **Gunicorn** | Production WSGI server | 22+ |
| **Docker** | Containerization | Latest |

### Frontend
| Technology | Purpose | Version |
|-----------|---------|---------|
| **React** | UI framework | 18+ |
| **Vite** | Build tool | 6+ |
| **React Router** | Client-side routing | 7+ |
| **Vanilla CSS** | Styling (no frameworks) | - |

### DevOps
| Technology | Purpose |
|-----------|---------|
| **Docker Compose** | Multi-container orchestration |
| **Nginx** | Reverse proxy (production) |
| **GitHub Actions** | CI/CD (planned) |

---

## 🧩 Microservices Breakdown

Each app is a self-contained service with its own models, serializers, views, and URLs.

### 1️⃣ Auth Service (`auth_app/`)

**Responsibility**: User authentication and token management

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/auth/register/` | POST | ❌ | Register new user |
| `/api/v1/auth/login/` | POST | ❌ | Login, returns JWT tokens |
| `/api/v1/auth/logout/` | POST | ✅ | Blacklist refresh token |
| `/api/v1/auth/refresh/` | POST | ❌ | Refresh access token |
| `/api/v1/auth/change-password/` | POST | ✅ | Change password |

**Key Features**:
- Email-based authentication (custom User model)
- JWT access + refresh token pair
- Token blacklisting on logout
- Password validation with Django validators
- Rate limiting (5 requests/min for auth endpoints)

---

### 2️⃣ Users Service (`users/`)

**Responsibility**: User profiles, skills, activity tracking, dashboard

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/users/profile/` | GET/PUT | ✅ | Get/update profile |
| `/api/v1/users/skills/` | GET/POST | ✅ | List/add skills |
| `/api/v1/users/skills/{id}/` | PUT/DELETE | ✅ | Update/remove skill |
| `/api/v1/users/activity/` | GET | ✅ | Activity feed (last 50) |
| `/api/v1/users/dashboard/` | GET | ✅ | Aggregated dashboard data |

**Models**:
- `User` — Custom user (email as identifier)
- `UserProfile` — Bio, avatar, experience, career goals, resume, streak
- `UserSkill` — Skills with proficiency levels
- `UserActivityLog` — Activity tracking for analytics

---

### 3️⃣ Content Service (`content/`)

**Responsibility**: Courses, modules, lessons, roadmaps, enrollments

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/content/categories/` | GET | ❌ | List categories |
| `/api/v1/content/tags/` | GET | ❌ | List tags |
| `/api/v1/content/courses/` | GET | ❌ | List courses (filterable) |
| `/api/v1/content/courses/{slug}/` | GET | ❌ | Course detail + modules |
| `/api/v1/content/courses/{slug}/enroll/` | POST | ✅ | Enroll in course |
| `/api/v1/content/courses/my_courses/` | GET | ✅ | My enrollments |
| `/api/v1/content/lessons/{id}/complete/` | POST | ✅ | Mark lesson complete |
| `/api/v1/content/roadmaps/` | GET | ❌ | List roadmaps |
| `/api/v1/content/roadmaps/{slug}/` | GET | ❌ | Roadmap detail + steps |

**Models**:
- `Category` — Course categories (DSA, System Design, Web Dev...)
- `Tag` — Content tags with colors
- `Course` — Courses with difficulty, access level, ratings
- `Module` — Sections within a course
- `Lesson` — Individual lessons (video/article/quiz/exercise)
- `Enrollment` — User-course enrollment tracking
- `LessonProgress` — Per-lesson completion
- `Roadmap` — Structured learning paths
- `RoadmapStep` — Weekly steps in a roadmap

**Performance**:
- `select_related` and `prefetch_related` for N+1 prevention
- Separate list/detail serializers (lightweight list, full detail)
- Redis caching for popular courses

---

### 4️⃣ Practice Service (`practice/`)

**Responsibility**: Questions, tests, scoring, attempt tracking

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/practice/questions/` | GET | ❌ | Browse questions (filter by type/difficulty) |
| `/api/v1/practice/questions/{slug}/` | GET | ❌ | Question detail + options |
| `/api/v1/practice/questions/{slug}/submit/` | POST | ✅ | Submit answer |
| `/api/v1/practice/tests/` | GET | ❌ | List available tests |
| `/api/v1/practice/tests/{slug}/` | GET | ❌ | Test detail + questions |
| `/api/v1/practice/tests/{slug}/start/` | POST | ✅ | Start test attempt |
| `/api/v1/practice/tests/{slug}/submit/{attempt_id}/` | POST | ✅ | Submit test |
| `/api/v1/practice/attempts/` | GET | ✅ | Test attempt history |
| `/api/v1/practice/attempts/{id}/` | GET | ✅ | Attempt detail + answers |

**Models**:
- `Question` — MCQ, Coding, System Design, Short Answer
- `MCQOption` — Options for MCQ (correct answer hidden until submission)
- `TestCase` — Input/output test cases for coding problems
- `Test` — Timed tests (practice, mock, company-specific, weekly)
- `TestAttempt` — Test session tracking
- `QuestionAttempt` — Individual answer records

**Scoring Engine** (`services.py`):
- Auto-evaluates MCQ answers
- Calculates test scores and percentages
- Updates question success rates
- Awards points to user profiles

---

### 5️⃣ Interviews Service (`interviews/`)

**Responsibility**: Mock interview booking and feedback

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/interviews/mentors/` | GET | ❌ | Browse mentors |
| `/api/v1/interviews/slots/` | GET | ❌ | Available slots |
| `/api/v1/interviews/book/` | POST | ✅ | Book a slot |
| `/api/v1/interviews/my-bookings/` | GET | ✅ | My bookings |
| `/api/v1/interviews/feedback/{booking_id}/` | POST | ✅ | Submit feedback (mentor only) |

**Models**:
- `Mentor` — Profile with specializations, rating, hourly rate
- `InterviewSlot` — Date/time availability
- `Booking` — Confirmed sessions
- `InterviewFeedback` — Detailed scoring (communication, problem-solving, coding)

**Key Features**:
- Pessimistic locking (`select_for_update`) for concurrent booking safety
- Mentor-only feedback submission via `IsMentor` permission
- Interview types: DSA, System Design, Behavioral, Frontend, Backend

---

### 6️⃣ Payments Service (`payments/`)

**Responsibility**: Subscriptions, transactions, invoicing

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/payments/plans/` | GET | ❌ | List subscription plans |
| `/api/v1/payments/subscribe/` | POST | ✅ | Create subscription |
| `/api/v1/payments/my-subscription/` | GET | ✅ | Current subscription |
| `/api/v1/payments/transactions/` | GET | ✅ | Transaction history |
| `/api/v1/payments/webhook/` | POST | ❌ | Payment gateway webhook |

**Models**:
- `Plan` — Subscription tiers (Starter ₹299, Pro ₹599, Elite ₹999)
- `Subscription` — Active/expired/cancelled subscriptions
- `Transaction` — Payment records (Razorpay-ready)
- `Invoice` — Billing records

**Plans**:
| Plan | Price | Features |
|------|-------|----------|
| **Starter** | ₹299/mo | MCQ Practice, Basic Roadmaps, 50 Questions/month |
| **Pro** | ₹599/mo | Unlimited Questions, All Courses, Mock Tests, Company Prep |
| **Elite** | ₹999/mo | Everything + Mock Interviews, Resume Review, 1-on-1 Mentoring |

---

### 7️⃣ Analytics Service (`analytics/`)

**Responsibility**: Performance tracking, streaks, leaderboards

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/api/v1/analytics/performance/` | GET | ✅ | Performance stats |
| `/api/v1/analytics/streak/` | GET | ✅ | Daily streak (30 days) |
| `/api/v1/analytics/leaderboard/` | GET | ❌ | Global/weekly/monthly ranks |
| `/api/v1/analytics/my-rank/` | GET | ✅ | Personal rank + percentile |

**Models**:
- `UserPerformance` — Weekly/monthly aggregated stats with topic breakdown
- `DailyStreak` — Daily activity tracking
- `LeaderboardEntry` — Cached rank positions

**Performance**:
- Leaderboard cached in Redis (5-minute TTL)
- Efficient rank calculation using `COUNT` queries

---

## 🗄 Database Schema

### Entity Relationship Overview

```
User ──┬── UserProfile (1:1)
       ├── UserSkill (1:N)
       ├── UserActivityLog (1:N)
       ├── Enrollment (N:M with Course)
       ├── LessonProgress (1:N)
       ├── TestAttempt (1:N)
       ├── QuestionAttempt (1:N)
       ├── Booking (1:N)
       ├── Subscription (1:N)
       └── Transaction (1:N)

Course ──┬── Module (1:N)
         │      └── Lesson (1:N)
         ├── Tag (M:N)
         └── Category (N:1)

Question ──┬── MCQOption (1:N)
           ├── TestCase (1:N)
           ├── Tag (M:N)
           └── Test (M:N)

Mentor ──── InterviewSlot (1:N) ──── Booking (1:1) ──── InterviewFeedback (1:1)

Plan ──── Subscription (1:N) ──── Transaction (1:N) ──── Invoice (1:1)
```

### Key Design Decisions

1. **UUID Primary Keys** — All models use UUID (`uuid4`) for security and distributed readiness
2. **Soft Deletes** — Courses and Roadmaps support soft deletion (`SoftDeleteModel`)
3. **Timestamps** — Every model has `created_at` and `updated_at` via `TimeStampedModel`
4. **JSON Fields** — Used for flexible data (company tags, mentor specializations, topic stats)
5. **Indexed Columns** — Heavy-read columns indexed (`email`, `slug`, `difficulty`, `created_at`)
6. **Unique Constraints** — Prevent duplicate enrollments, skills, streaks

---

## 📁 Project Structure

```
devcareer-micro/
│
├── config/                          # Project configuration
│   ├── __init__.py                  # Celery app registration
│   ├── celery.py                    # Celery configuration
│   ├── urls.py                      # Root URL config (API Gateway)
│   ├── wsgi.py                      # WSGI entry point
│   ├── asgi.py                      # ASGI entry point
│   └── settings/
│       ├── __init__.py              # Defaults to development
│       ├── base.py                  # Shared settings
│       ├── development.py           # Dev settings (DEBUG=True)
│       └── production.py            # Prod settings (security hardened)
│
├── core/                            # Shared utilities
│   ├── models.py                    # TimeStampedModel, SoftDeleteModel
│   ├── decorators.py                # query_debugger, cache_result
│   ├── permissions.py               # IsOwnerOrReadOnly, IsSubscribed, IsMentor
│   ├── pagination.py                # Standard/Small/Large pagination
│   ├── middleware.py                # Request logging middleware
│   └── management/commands/
│       └── seed_data.py             # Database seeding command
│
├── users/                           # 👤 User Service
│   ├── models.py                    # User, UserProfile, UserSkill, ActivityLog
│   ├── serializers.py               # Profile, Dashboard, Activity serializers
│   ├── views.py                     # Profile, Skills, Dashboard, Activity views
│   ├── urls.py                      # /api/v1/users/
│   ├── signals.py                   # Auto-create profile on registration
│   └── admin.py                     # Admin configuration
│
├── auth_app/                        # 🔐 Auth Service
│   ├── serializers.py               # Register, Login, PasswordReset serializers
│   ├── views.py                     # Register, Login, Logout, ChangePassword
│   ├── urls.py                      # /api/v1/auth/
│   └── admin.py
│
├── content/                         # 📚 Content Service
│   ├── models.py                    # Course, Module, Lesson, Roadmap, Tag, etc.
│   ├── serializers.py               # Course list/detail, Module, Lesson, Roadmap
│   ├── views.py                     # CRUD + enrollment + progress tracking
│   ├── urls.py                      # /api/v1/content/
│   └── admin.py                     # Inline editing for modules/lessons
│
├── practice/                        # 🧠 Practice Service
│   ├── models.py                    # Question, MCQOption, Test, TestAttempt
│   ├── serializers.py               # Question (hides answers), Test, Attempt
│   ├── views.py                     # Questions, Tests, Submit, Results
│   ├── services.py                  # ScoringEngine (MCQ eval, test scoring)
│   ├── urls.py                      # /api/v1/practice/
│   └── admin.py                     # Inline MCQ options & test cases
│
├── interviews/                      # 🎥 Interview Service
│   ├── models.py                    # Mentor, InterviewSlot, Booking, Feedback
│   ├── serializers.py               # Mentor, Slot, Booking, Feedback serializers
│   ├── views.py                     # Browse mentors, book slots, feedback
│   ├── urls.py                      # /api/v1/interviews/
│   └── admin.py
│
├── payments/                        # 💳 Payments Service
│   ├── models.py                    # Plan, Subscription, Transaction, Invoice
│   ├── serializers.py               # Plan, Subscription, Transaction serializers
│   ├── views.py                     # Plans, Subscribe, Transactions, Webhook
│   ├── urls.py                      # /api/v1/payments/
│   └── admin.py
│
├── analytics/                       # 📊 Analytics Service
│   ├── models.py                    # UserPerformance, DailyStreak, Leaderboard
│   ├── serializers.py               # Performance, Streak, Leaderboard serializers
│   ├── views.py                     # Stats, Streaks, Leaderboard, Rank
│   ├── urls.py                      # /api/v1/analytics/
│   └── admin.py
│
├── frontend/                        # ⚛️ React Frontend (Vite)
│   ├── src/
│   │   ├── components/              # Reusable UI components
│   │   ├── pages/                   # Page components
│   │   ├── services/                # API service layer
│   │   ├── contexts/                # Auth context
│   │   ├── App.jsx                  # Root component
│   │   ├── App.css                  # Global styles
│   │   └── main.jsx                 # Entry point
│   ├── package.json
│   └── vite.config.js
│
├── docker-compose.yml               # Full stack Docker orchestration
├── Dockerfile                       # Backend Docker image
├── requirements.txt                 # Python dependencies
├── manage.py                        # Django CLI
├── .env                             # Environment variables
├── .gitignore                       # Git ignore rules
└── README.md                        # This file
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.11+**
- **Node.js 18+** (for React frontend)
- **Docker & Docker Compose**
- **PostgreSQL 15** (or use Docker)
- **Redis 7** (or use Docker)

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone https://github.com/your-username/devcareer-micro.git
cd devcareer-micro

# Start all services
docker compose up --build -d

# Check status
docker compose ps

# Seed the database with sample data
docker exec devcareer_backend python manage.py seed_data

# View logs
docker logs devcareer_backend --tail 50
```

**Services will be available at:**
- Backend API: http://localhost:8000
- Admin Panel: http://localhost:8000/admin/
- React Frontend: http://localhost:5173
- PostgreSQL: localhost:5433
- Redis: localhost:6380

### Option 2: Local Development

```bash
# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env           # Edit as needed

# Run migrations
python manage.py makemigrations
python manage.py migrate

# Seed database
python manage.py seed_data

# Create superuser (optional)
python manage.py createsuperuser

# Run server
python manage.py runserver

# In another terminal — start Celery worker
celery -A config worker -l info

# In another terminal — start React frontend
cd frontend
npm install
npm run dev
```

---

## 🐳 Docker Setup

### Services

| Service | Image | Container | Port (External) |
|---------|-------|-----------|-----------------|
| PostgreSQL | `postgres:15` | `devcareer_db` | 5433 |
| Redis | `redis:7-alpine` | `devcareer_redis` | 6380 |
| Django Backend | Custom | `devcareer_backend` | 8000 |
| Celery Worker | Custom | `devcareer_celery` | - |
| Celery Beat | Custom | `devcareer_beat` | - |

### Common Commands

```bash
# Start services
docker compose up -d

# Rebuild after code changes
docker compose up --build -d

# Stop services
docker compose down

# Stop and remove volumes (fresh DB)
docker compose down -v

# View backend logs
docker logs devcareer_backend --tail 100 -f

# Run Django management commands
docker exec devcareer_backend python manage.py migrate
docker exec devcareer_backend python manage.py seed_data
docker exec devcareer_backend python manage.py createsuperuser

# Access Django shell
docker exec -it devcareer_backend python manage.py shell

# Access PostgreSQL
docker exec -it devcareer_db psql -U postgres -d devcareer
```

---

## 🌱 Seed Data

Run `python manage.py seed_data` to populate:

| Entity | Count | Details |
|--------|-------|---------|
| Admin User | 1 | `admin@devevate.com` / `admin123` |
| Test Users | 5 | `dev1@test.com` to `dev5@test.com` / `test123` |
| Mentor | 1 | `mentor@devevate.com` / `mentor123` |
| Categories | 6 | DSA, System Design, Web Dev, Database, DevOps, Behavioral |
| Tags | 14 | Python, JavaScript, React, Django, SQL, DSA, etc. |
| Courses | 3 | DSA Masterclass, System Design Prep, Full Stack Django+React |
| Modules | 7 | Spread across courses |
| Lessons | 18 | Video, Article, Exercise content types |
| Questions | 4 | MCQs with options (Easy, Medium, Hard) |
| Tests | 1 | DSA Basics Assessment (30 min) |
| Roadmaps | 1 | Full Stack Developer 2024 (12 weeks) |
| Plans | 3 | Starter ₹299, Pro ₹599, Elite ₹999 |
| Interview Slots | 21 | 7 days × 3 slots per day |

---

## 📊 Scaling Strategy

### Expected Load at 10 Lakh Users

| Metric | Value |
|--------|-------|
| Registered Users | 10,00,000 |
| Daily Active Users (DAU) | 1,00,000 – 2,00,000 |
| Concurrent Users | 10,000 – 20,000 |
| Peak RPS | 2,000 – 5,000 |

### Scaling Techniques

#### 1. Horizontal Scaling
- Multiple Django instances behind Nginx load balancer
- Gunicorn with 3 workers per container
- Docker Swarm / Kubernetes for orchestration

#### 2. Caching Layer (Redis)
```python
# Already implemented with @cache_result decorator
- Course lists → 5 min TTL
- Question bank → 5 min TTL
- Leaderboard → 5 min TTL
- User session data
```

#### 3. Database Optimization
```python
# Already implemented patterns:
- select_related() for FK joins
- prefetch_related() for M2M joins
- .only() for field-level selection
- Indexed columns on heavy-query fields
- UUID primary keys for distributed readiness
- Connection pooling (CONN_MAX_AGE=600)
```

#### 4. Background Processing (Celery)
- Email notifications
- Score calculations
- Leaderboard updates
- Report generation
- Subscription expiry checks

#### 5. Read Replicas (Phase 2)
```python
# Django database routing for read/write split
DATABASES = {
    'default': {...},      # Write DB
    'replica': {...},      # Read DB
}
```

---

## ⚡ Performance Optimizations

| Optimization | Applied To | Technique |
|-------------|-----------|-----------|
| N+1 Prevention | All list views | `select_related`, `prefetch_related` |
| Pagination | All list endpoints | `PageNumberPagination` (20 per page) |
| Separate Serializers | Courses, Questions | Lightweight list vs. full detail |
| Query Debugging | Core decorator | `@query_debugger` logs query count + time |
| Result Caching | Core decorator | `@cache_result(timeout)` with Redis |
| Leaderboard Cache | Analytics | Redis cache with 5-min TTL |
| Throttling | All endpoints | 200/min (user), 30/min (anon) |
| Connection Pooling | Production | `CONN_MAX_AGE=600` |
| DB Indexes | 15+ columns | Email, slug, difficulty, created_at, etc. |

---

## 🔐 Security

| Layer | Implementation |
|-------|---------------|
| Authentication | JWT (access + refresh tokens) |
| Token Blacklisting | SimpleJWT blacklist on logout |
| Password Validation | Django's 4 built-in validators |
| CORS | `django-cors-headers` (restricted in production) |
| Rate Limiting | DRF throttling (user + anon rates) |
| CSRF | Django middleware |
| XSS Protection | `SECURE_BROWSER_XSS_FILTER = True` |
| Content Type Sniffing | `SECURE_CONTENT_TYPE_NOSNIFF = True` |
| HSTS | 1-year duration with subdomains |
| SSL Redirect | Forced in production |
| Secure Cookies | Session + CSRF cookies secure in production |
| Custom Permissions | IsOwnerOrReadOnly, IsSubscribed, IsMentor |
| Pessimistic Locking | `select_for_update()` for interview booking |

---

## 💰 Monetization Model

| Revenue Stream | Price | Gate |
|---------------|-------|------|
| Free MCQs | ₹0 | 50 questions/month |
| Starter Subscription | ₹299/month | Basic access |
| Pro Subscription | ₹599/month | Full access |
| Elite Subscription | ₹999/month | Premium + Mentoring |
| Company-Specific Tests | ₹99–499 each | One-time purchase |
| Mock Interview Sessions | ₹500+/session | Based on mentor rate |

### Market Opportunity
- India produces **15+ lakh engineers yearly**
- Massive interview prep demand (₹5000 Cr+ market)
- Multi-language support (English + Hindi + Kannada) unlocks Tier 2/3 cities

---

## 🗺 Feature Roadmap

### Phase 1 — MVP ✅ (Current)
- [x] JWT Authentication (Register, Login, Logout)
- [x] User profiles with skills tracking
- [x] Course catalog with modules & lessons
- [x] MCQ practice with auto-scoring
- [x] Timed tests
- [x] Roadmaps
- [x] Leaderboard
- [x] Subscription plans
- [x] Mock interview booking
- [x] Admin panel
- [x] Docker deployment
- [x] React frontend

### Phase 2 — Growth
- [ ] Coding problem execution (sandboxed containers)
- [ ] Real-time code editor (Monaco)
- [ ] Discussion forums per question
- [ ] Course progress certificates
- [ ] Email notifications (Celery + SendGrid)
- [ ] Razorpay payment integration
- [ ] OAuth login (Google, GitHub)
- [ ] Read replica database setup

### Phase 3 — Scale
- [ ] AI-powered resume review (GPT)
- [ ] AI interview feedback
- [ ] System design whiteboard tool
- [ ] Company-specific prep packs
- [ ] Video mock interviews (WebRTC)
- [ ] Mobile app (React Native)
- [ ] Multi-language support (Hindi, Kannada)
- [ ] Microservices split + Kubernetes

---

## 🧪 Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run specific app tests
python -m pytest practice/
python -m pytest users/

# Run in Docker
docker exec devcareer_backend python -m pytest
```

---

## 👥 Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Style
- Python: `black` formatter, `flake8` linter
- JavaScript: ESLint + Prettier

---

## 📜 License

This project is licensed under the MIT License.

---

## 🙏 Acknowledgements

Built with ❤️ for the Indian developer community.

**DevElevate** — *Elevate your career, one question at a time.*
