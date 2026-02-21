# DevElevate - Implementation Plan

## 🎯 Platform: Interview + Career Growth Platform for Developers (10L+ users)

---

## Architecture: Modular Monolith → Microservices

### Strategy
Start as a **modular monolith** (single Django project with well-separated apps), then split into microservices when scale demands it. This avoids premature complexity while keeping clean boundaries.

---

## 📁 Project Structure

```
devcareer-micro/
├── config/                    # Django project settings
│   ├── settings/
│   │   ├── base.py           # Shared settings
│   │   ├── development.py    # Dev settings
│   │   └── production.py     # Prod settings
│   ├── urls.py               # Root URL config (API gateway)
│   ├── celery.py             # Celery configuration
│   └── wsgi.py / asgi.py
│
├── core/                      # Shared utilities
│   ├── models.py             # Base model (timestamps, soft delete)
│   ├── decorators.py         # query_debugger, cache_result
│   ├── permissions.py        # Custom DRF permissions
│   ├── pagination.py         # Custom pagination
│   └── middleware.py         # Request logging, tenant
│
├── users/                     # User Service (App 1)
│   ├── models.py             # UserProfile, UserSkill, Subscription
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── signals.py
│
├── auth_app/                  # Auth Service (App 2)
│   ├── models.py             # TokenBlacklist
│   ├── serializers.py        # Login, Register, Password Reset
│   ├── views.py
│   ├── urls.py
│   └── throttles.py
│
├── content/                   # Content Service (App 3)
│   ├── models.py             # Course, Module, Lesson, Roadmap, Tag
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── services.py
│
├── practice/                  # Practice Service (App 4)
│   ├── models.py             # Question, Test, TestAttempt, Answer
│   ├── serializers.py
│   ├── views.py
│   ├── urls.py
│   └── services.py           # Scoring engine
│
├── interviews/                # Interview Simulation (App 5)
│   ├── models.py             # InterviewSlot, Booking, Mentor, Feedback
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── payments/                  # Payment Service (App 6)
│   ├── models.py             # Subscription, Transaction, Invoice
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── analytics/                 # Analytics Service (App 7)
│   ├── models.py             # UserPerformance, Leaderboard
│   ├── serializers.py
│   ├── views.py
│   └── urls.py
│
├── frontend/                  # React App
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/         # API service layer
│   │   ├── store/            # State management
│   │   └── App.jsx
│   └── package.json
│
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
├── .env
└── manage.py
```

---

## 🗄 Database Schema (All Services)

### Phase 1 - MVP (Current Build)

#### 1. Users App
- `UserProfile` (extends Django User)
- `UserSkill`
- `UserSubscription`
- `UserActivityLog`

#### 2. Auth App
- Uses Django's built-in User model
- `TokenBlacklist` for JWT

#### 3. Content App
- `Category`
- `Course`
- `Module`
- `Lesson`
- `Roadmap`
- `RoadmapStep`
- `Tag`

#### 4. Practice App
- `Question` (MCQ, Coding, System Design)
- `QuestionTag`
- `Test`
- `TestAttempt`
- `Answer`
- `CodingSubmission`

#### 5. Interviews App
- `Mentor`
- `InterviewSlot`
- `Booking`
- `InterviewFeedback`

#### 6. Payments App
- `Plan`
- `Subscription`
- `Transaction`
- `Invoice`

#### 7. Analytics App
- `UserPerformance`
- `DailyStreak`
- `LeaderboardEntry`

---

## 🔌 API Endpoints

### Auth (`/api/v1/auth/`)
- POST `/register/`
- POST `/login/`
- POST `/logout/`
- POST `/refresh/`
- POST `/password-reset/`
- POST `/password-reset-confirm/`

### Users (`/api/v1/users/`)
- GET/PUT `/profile/`
- GET/POST `/skills/`
- GET `/activity/`
- GET `/dashboard/`

### Content (`/api/v1/content/`)
- GET `/courses/`
- GET `/courses/{id}/`
- GET `/courses/{id}/modules/`
- GET `/roadmaps/`
- GET `/roadmaps/{id}/`
- GET `/lessons/{id}/`

### Practice (`/api/v1/practice/`)
- GET `/questions/`
- GET `/questions/{id}/`
- POST `/questions/{id}/submit/`
- GET `/tests/`
- POST `/tests/{id}/start/`
- POST `/tests/{id}/submit/`
- GET `/tests/{id}/result/`

### Interviews (`/api/v1/interviews/`)
- GET `/mentors/`
- GET `/slots/`
- POST `/book/`
- GET `/my-bookings/`
- POST `/feedback/`

### Payments (`/api/v1/payments/`)
- GET `/plans/`
- POST `/subscribe/`
- GET `/transactions/`
- POST `/webhook/`

### Analytics (`/api/v1/analytics/`)
- GET `/performance/`
- GET `/leaderboard/`
- GET `/streak/`

---

## 📊 Scaling Strategy

| Users   | Architecture          | DB Strategy           |
|---------|----------------------|----------------------|
| 0-10k   | Monolith             | Single PostgreSQL    |
| 10k-50k | Modular Monolith     | Read replicas        |
| 50k-1L  | Start splitting      | Separate DBs         |
| 1L-10L  | Full Microservices   | Sharding + Replicas  |

---

## 🔥 Build Order

### Step 1: Core + Auth + Users (THIS SESSION)
### Step 2: Content Service
### Step 3: Practice Service
### Step 4: Analytics Service
### Step 5: Interview + Payment Services
### Step 6: React Frontend
### Step 7: Docker + DevOps
