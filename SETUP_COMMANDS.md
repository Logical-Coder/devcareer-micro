# 🛠 DevElevate — Complete Setup Commands Guide

> Every command you need to set up, run, and manage this project — explained line by line for interview preparation.

---

## 📋 Table of Contents
1. [Prerequisites Installation](#1-prerequisites-installation)
2. [Python Virtual Environment](#2-python-virtual-environment)
3. [Django Project Setup](#3-django-project-setup)
4. [Database Setup (PostgreSQL)](#4-database-setup-postgresql)
5. [Redis Setup](#5-redis-setup)
6. [Django Migrations](#6-django-migrations)
7. [Seed Data](#7-seed-data)
8. [Running the Server](#8-running-the-server)
9. [Celery (Background Tasks)](#9-celery-background-tasks)
10. [Docker Setup](#10-docker-setup)
11. [React Frontend Setup](#11-react-frontend-setup)
12. [Git Commands](#12-git-commands)
13. [Testing Commands](#13-testing-commands)
14. [Django Admin Commands](#14-django-admin-commands)
15. [Database Shell Commands](#15-database-shell-commands)
16. [Troubleshooting](#16-troubleshooting)

---

## 1. Prerequisites Installation

```bash
# ─── Install Python 3.11+ ────────────────────────────────
# Python is the core language for Django backend
# Download from: https://www.python.org/downloads/
# During installation, CHECK "Add Python to PATH"
python --version
# Expected: Python 3.11.x or higher
# WHY: Django 5.1+ requires Python 3.10+

# ─── Install Node.js 18+ ─────────────────────────────────
# Node.js is needed to run the React frontend
# Download from: https://nodejs.org/
node --version
# Expected: v18.x.x or higher
# WHY: Vite (our build tool) requires Node 18+

npm --version
# Expected: 9.x.x or higher
# WHY: npm is Node's package manager, used to install React dependencies

# ─── Install Docker Desktop ──────────────────────────────
# Docker containerizes our services (PostgreSQL, Redis, Django)
# Download from: https://www.docker.com/products/docker-desktop/
docker --version
# Expected: Docker version 24.x.x or higher

docker compose version
# Expected: Docker Compose version v2.x.x
# WHY: docker compose orchestrates multiple containers (DB, Redis, Backend)
# NOTE: Old syntax was "docker-compose" (with hyphen), new syntax is "docker compose" (space)

# ─── Install Git ─────────────────────────────────────────
# Git is our version control system
git --version
# Expected: git version 2.x.x
```

---

## 2. Python Virtual Environment

```bash
# ─── Navigate to project directory ───────────────────────
cd c:\Users\mjpra\Documents\career\devcareer-micro
# WHY: All commands must run from the project root directory

# ─── Create virtual environment ──────────────────────────
python -m venv venv
# WHAT: Creates an isolated Python environment in the "venv/" folder
# WHY: Prevents package conflicts between different projects
# "python -m venv" = Run the venv module
# "venv" = Name of the folder to create
# This creates: venv/Scripts/python.exe, venv/Scripts/pip.exe, etc.

# ─── Activate virtual environment (Windows) ──────────────
venv\Scripts\activate
# WHAT: Activates the virtual environment
# AFTER: Your terminal prompt will show "(venv)" prefix
# WHY: All pip installs will now go into venv/, not global Python
# On Linux/Mac: source venv/bin/activate

# ─── Verify activation ──────────────────────────────────
where python
# Should show: c:\Users\...\devcareer-micro\venv\Scripts\python.exe
# WHY: Confirms we're using the virtual environment's Python

# ─── Install all dependencies ────────────────────────────
pip install -r requirements.txt
# WHAT: Reads requirements.txt and installs every package listed
# "-r" = Read from file
# This installs: Django, DRF, psycopg2, redis, celery, etc.
# Takes 1-3 minutes depending on internet speed

# ─── Verify Django installation ──────────────────────────
python -c "import django; print(django.get_version())"
# Expected: 5.1.x
# WHY: Quick check that Django installed correctly

# ─── Deactivate virtual environment (when done) ─────────
deactivate
# WHAT: Exits the virtual environment
# WHY: Returns to global Python (use when you're done working)
```

---

## 3. Django Project Setup

```bash
# ─── How this project was originally created ─────────────
# (You don't need to run this — it's already done)
# django-admin startproject config .
# WHAT: Creates a new Django project named "config" in current directory
# "django-admin" = Django's command-line tool
# "startproject" = Create a new project
# "config" = Name of the project (settings, urls, wsgi will be in config/)
# "." = Create in current directory (not a subdirectory)

# ─── How each app was created ────────────────────────────
# (Already done — these created the app folders)
# python manage.py startapp users
# python manage.py startapp auth_app
# python manage.py startapp content
# python manage.py startapp practice
# python manage.py startapp interviews
# python manage.py startapp payments
# python manage.py startapp analytics
# python manage.py startapp core
# WHAT: Creates a new Django app with models.py, views.py, admin.py, etc.
# WHY: Each app is a separate microservice module
# "manage.py" = Project-level Django management script
# "startapp" = Create a new app
# Each app gets: models.py, views.py, admin.py, apps.py, tests.py, migrations/

# ─── Check the project for errors ───────────────────────
python manage.py check
# WHAT: Validates your entire Django configuration
# Checks: models, settings, URLs, middleware, etc.
# Expected: "System check identified no issues (0 silenced)."
# WHY: Always run this after making model or settings changes

# ─── Check specific app ─────────────────────────────────
python manage.py check users
# WHAT: Checks only the 'users' app for errors
# WHY: Faster when you only changed one app
```

---

## 4. Database Setup (PostgreSQL)

```bash
# ─── Option A: Run PostgreSQL via Docker (Recommended) ───
docker run -d \
  --name pg-dev \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=devcareer \
  -p 5432:5432 \
  postgres:15
# WHAT: Starts a PostgreSQL 15 container
# "-d" = Run in background (detached mode)
# "--name pg-dev" = Name the container "pg-dev"
# "-e POSTGRES_PASSWORD=postgres" = Set the database password
# "-e POSTGRES_DB=devcareer" = Auto-create a database called "devcareer"
# "-p 5432:5432" = Map container's port 5432 to host's port 5432
# "postgres:15" = Use the official PostgreSQL 15 image from Docker Hub

# ─── Check if PostgreSQL container is running ────────────
docker ps --filter "name=pg-dev"
# WHAT: Lists running containers filtered by name
# Expected: Shows pg-dev container with status "Up"

# ─── Stop PostgreSQL container ───────────────────────────
docker stop pg-dev
# WHAT: Gracefully stops the container (data is preserved)

# ─── Start PostgreSQL container again ────────────────────
docker start pg-dev
# WHAT: Restarts the stopped container (data is still there)

# ─── Remove PostgreSQL container (WARNING: data lost) ────
docker rm -f pg-dev
# WHAT: Force removes the container
# "-f" = Force (even if running)
# WARNING: This deletes all data unless you used a volume

# ─── Option B: Install PostgreSQL locally ────────────────
# Download from: https://www.postgresql.org/download/
# After installation, open pgAdmin or psql:
psql -U postgres
# WHAT: Opens PostgreSQL interactive terminal as user "postgres"
# Then create the database:
CREATE DATABASE devcareer;
# WHAT: Creates a new database for our project
\q
# WHAT: Exit psql
```

---

## 5. Redis Setup

```bash
# ─── Run Redis via Docker ────────────────────────────────
docker run -d --name redis-dev -p 6379:6379 redis:7-alpine
# WHAT: Starts a Redis 7 server in a container
# "-d" = Run in background
# "--name redis-dev" = Name it "redis-dev"
# "-p 6379:6379" = Map Redis default port
# "redis:7-alpine" = Use lightweight Alpine-based Redis image
# WHY Redis is needed:
#   1. Caching: Stores frequently accessed data (leaderboard, courses)
#   2. Message Broker: Celery uses Redis to queue background tasks
#   3. Session Storage: Can store user sessions (optional)

# ─── Test Redis is working ───────────────────────────────
docker exec redis-dev redis-cli ping
# Expected: PONG
# WHAT: Runs "redis-cli ping" inside the container
# "docker exec" = Execute a command inside a running container
# "redis-cli" = Redis command-line interface
# "ping" = Check if Redis is responding

# ─── Check Redis data ───────────────────────────────────
docker exec -it redis-dev redis-cli
# WHAT: Opens interactive Redis CLI
# "-it" = Interactive + Terminal (allows you to type commands)
# Type "KEYS *" to see all cached keys
# Type "GET key_name" to see a value
# Type "exit" to quit
```

---

## 6. Django Migrations

```bash
# ─── What are migrations? ────────────────────────────────
# Migrations are Django's way of tracking changes to your database schema.
# When you modify a model (add field, change type), Django generates a
# migration file that describes the change. Then you "apply" it to update the DB.

# ─── Step 1: Generate migration files ───────────────────
python manage.py makemigrations
# WHAT: Scans all models.py files, compares with existing migrations,
#        and generates new migration files for any changes detected.
# OUTPUT: "Migrations for 'users': users/migrations/0001_initial.py"
# Files created in: each_app/migrations/0001_initial.py
# WHY: This only CREATES the migration files, doesn't touch the database yet

# ─── Generate migrations for specific app ────────────────
python manage.py makemigrations users
# WHAT: Only generates migrations for the 'users' app
# WHY: Faster and more targeted than scanning all apps

# ─── Generate for multiple specific apps ─────────────────
python manage.py makemigrations users auth_app content practice interviews payments analytics core
# WHAT: Generates migrations for all 8 apps in one command
# WHY: Ensures correct dependency ordering between apps
# IMPORTANT: 'users' should be FIRST because other apps reference User model

# ─── Step 2: Apply migrations to database ────────────────
python manage.py migrate
# WHAT: Reads all migration files and executes SQL against the database
# This creates/modifies tables, indexes, constraints
# OUTPUT: "Applying users.0001_initial... OK" (for each migration)
# WHY: This actually creates the tables in PostgreSQL

# ─── Apply migrations for specific app ───────────────────
python manage.py migrate users
# WHAT: Only applies pending migrations for the 'users' app

# ─── View migration status ──────────────────────────────
python manage.py showmigrations
# WHAT: Shows all migrations and whether they've been applied
# [X] = Applied, [ ] = Pending
# WHY: Debug which migrations have/haven't run

# ─── View the SQL a migration would execute ──────────────
python manage.py sqlmigrate users 0001
# WHAT: Shows the raw SQL that migration 0001 for 'users' would execute
# WHY: Helps you understand exactly what Django does under the hood
# Great for interview questions about ORM vs raw SQL!

# ─── Rollback a migration ───────────────────────────────
python manage.py migrate users 0001
# WHAT: Rolls back the 'users' app to migration 0001
# All migrations after 0001 are reversed (tables/columns dropped)
# WARNING: This can destroy data! Use carefully.

# ─── Rollback ALL migrations for an app ──────────────────
python manage.py migrate users zero
# WHAT: Removes all tables created by the 'users' app
# "zero" = Go back to "no migrations applied"
```

---

## 7. Seed Data

```bash
# ─── Seed the database with sample data ──────────────────
python manage.py seed_data
# WHAT: Runs our custom management command (core/management/commands/seed_data.py)
# Creates: Admin user, test users, categories, tags, courses, questions, plans, mentors
# WHY: Gives you realistic data to test the app without manual entry

# ─── Run via Docker ──────────────────────────────────────
docker exec devcareer_backend python manage.py seed_data
# WHAT: Runs the seed command inside the Docker container
# "docker exec" = Execute command in running container
# "devcareer_backend" = Container name
# "python manage.py seed_data" = The command to run
```

---

## 8. Running the Server

```bash
# ─── Start Django development server ─────────────────────
python manage.py runserver
# WHAT: Starts Django's built-in development server
# Default: http://127.0.0.1:8000/
# WHY: For local development and testing
# NOTE: NOT for production! Use Gunicorn in production.

# ─── Run on a specific port ─────────────────────────────
python manage.py runserver 8080
# WHAT: Runs on port 8080 instead of default 8000

# ─── Run accessible from network ────────────────────────
python manage.py runserver 0.0.0.0:8000
# WHAT: Binds to all network interfaces (not just localhost)
# WHY: Allows other devices on your network to access the server
# "0.0.0.0" = Listen on all available IP addresses

# ─── Production server (Gunicorn) ────────────────────────
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 3
# WHAT: Starts Gunicorn WSGI server for production
# "config.wsgi:application" = Points to config/wsgi.py's application object
# "--bind 0.0.0.0:8000" = Listen on all interfaces, port 8000
# "--workers 3" = Spawn 3 worker processes
# WHY: Gunicorn handles multiple requests concurrently (unlike runserver)
# Rule of thumb: workers = (2 × CPU cores) + 1
```

---

## 9. Celery (Background Tasks)

```bash
# ─── Start Celery worker ─────────────────────────────────
celery -A config worker -l info
# WHAT: Starts a Celery worker that processes background tasks
# "-A config" = Use the Celery app defined in config/celery.py
# "worker" = Run as a worker (processes tasks from the queue)
# "-l info" = Log level: info (shows task execution details)
# WHY: Handles async tasks like sending emails, updating leaderboard
# Redis must be running for this to work!

# ─── Start Celery beat (task scheduler) ──────────────────
celery -A config beat -l info
# WHAT: Starts the task scheduler (like cron for Celery)
# "beat" = Periodic task scheduler
# WHY: Runs scheduled tasks (e.g., expire subscriptions daily)
# Needs to run alongside the worker

# ─── Start both worker and beat together ─────────────────
celery -A config worker --beat -l info
# WHAT: Runs worker and beat in a single process
# WHY: Convenient for development (1 terminal instead of 2)
# NOTE: Don't use this in production — run them separately

# ─── Monitor Celery tasks ───────────────────────────────
celery -A config flower
# WHAT: Starts Flower, a web-based Celery monitoring tool
# Opens at: http://localhost:5555
# WHY: See real-time task execution, success/failure, timing
# NOTE: Requires "pip install flower" first
```

---

## 10. Docker Setup

```bash
# ─── Build and start all services ────────────────────────
docker compose up --build -d
# WHAT: Builds Docker images and starts all containers
# "--build" = Rebuild images (needed after code changes)
# "-d" = Detached mode (run in background)
# Services started: db (PostgreSQL), redis, backend, celery_worker, celery_beat
# First run takes 2-5 minutes (downloads images, installs packages)

# ─── Start without rebuilding ────────────────────────────
docker compose up -d
# WHAT: Starts containers using existing images
# WHY: Faster when you haven't changed Dockerfile or requirements.txt

# ─── View running containers ─────────────────────────────
docker compose ps
# WHAT: Shows status of all services defined in docker-compose.yml
# Shows: Name, Status, Ports

# ─── View logs ───────────────────────────────────────────
docker logs devcareer_backend --tail 50
# WHAT: Shows last 50 lines of backend container logs
# "--tail 50" = Only show last 50 lines

docker logs devcareer_backend -f
# WHAT: Follow/stream logs in real-time
# "-f" = Follow (like "tail -f")
# Press Ctrl+C to stop following

# ─── Stop all services ──────────────────────────────────
docker compose down
# WHAT: Stops and removes all containers
# Data in volumes (postgres_data) is preserved

# ─── Stop and delete everything (fresh start) ────────────
docker compose down -v
# WHAT: Stops containers AND deletes volumes
# "-v" = Remove volumes (database data will be DELETED)
# WARNING: This destroys all database data!
# WHY: Use when you need a completely fresh database

# ─── Rebuild just one service ────────────────────────────
docker compose up --build backend -d
# WHAT: Rebuilds and restarts only the backend service
# WHY: Faster than rebuilding everything

# ─── Execute command in container ────────────────────────
docker exec devcareer_backend python manage.py migrate
# WHAT: Runs a command inside the running backend container
# "docker exec" = Execute in container
# "devcareer_backend" = Container name
# "python manage.py migrate" = The command

# ─── Open interactive shell in container ─────────────────
docker exec -it devcareer_backend bash
# WHAT: Opens a bash shell inside the container
# "-it" = Interactive Terminal
# Type "exit" to leave

# ─── Access Django shell in container ────────────────────
docker exec -it devcareer_backend python manage.py shell
# WHAT: Opens Django's Python shell with project context loaded
# WHY: Test queries, debug models, check data
# Example: from users.models import User; User.objects.count()

# ─── Create superuser in container ───────────────────────
docker exec -it devcareer_backend python manage.py createsuperuser
# WHAT: Interactively creates an admin user
# You'll be prompted for: username, email, password

# ─── Check container resource usage ─────────────────────
docker stats --no-stream
# WHAT: Shows CPU, memory, network usage of all containers
# "--no-stream" = Show once (not continuously)
```

---

## 11. React Frontend Setup

```bash
# ─── Navigate to frontend directory ──────────────────────
cd frontend
# WHAT: Enter the React frontend folder

# ─── How the project was created (already done) ─────────
# npx -y create-vite@latest frontend --template react
# WHAT: Creates a new Vite + React project
# "npx" = Node Package eXecute (runs packages without installing globally)
# "-y" = Auto-yes (skip confirmation prompts)
# "create-vite@latest" = Use latest version of create-vite
# "frontend" = Folder name
# "--template react" = Use React template (not TypeScript)

# ─── Install dependencies ───────────────────────────────
npm install
# WHAT: Reads package.json and installs all listed dependencies
# Creates: node_modules/ folder (thousands of files)
# Creates: package-lock.json (locks exact versions)

# ─── Install React Router ───────────────────────────────
npm install react-router-dom
# WHAT: Installs React Router for client-side navigation
# "react-router-dom" = Router library for web (browser) React apps
# WHY: Enables /courses, /practice, /login routes without page reload

# ─── Start development server ────────────────────────────
npm run dev
# WHAT: Starts Vite's development server
# Default: http://localhost:5173/
# Features: Hot Module Replacement (instant updates when you save)
# "npm run dev" = Runs the "dev" script from package.json
# Underlying command: "vite" (Vite's CLI)

# ─── Build for production ───────────────────────────────
npm run build
# WHAT: Creates optimized production bundle in dist/ folder
# Minifies JS, CSS; tree-shakes unused code; splits chunks
# Output: dist/index.html, dist/assets/*.js, dist/assets/*.css
# WHY: Production builds are 10x smaller and faster than dev mode

# ─── Preview production build ────────────────────────────
npm run preview
# WHAT: Serves the production build locally for testing
# WHY: Verify the production build works before deploying

# ─── Check for security vulnerabilities ─────────────────
npm audit
# WHAT: Scans dependencies for known security issues
# WHY: Identifies packages with CVEs (Common Vulnerabilities and Exposures)

# ─── Fix vulnerabilities ────────────────────────────────
npm audit fix
# WHAT: Automatically updates packages to fix known vulnerabilities
```

---

## 12. Git Commands

```bash
# ─── Initialize git repository (already done) ────────────
git init
# WHAT: Creates a new .git/ directory to track changes

# ─── Check status ───────────────────────────────────────
git status
# WHAT: Shows modified, staged, and untracked files
# Red = Modified but not staged
# Green = Staged (ready to commit)

# ─── Stage all files ─────────────────────────────────────
git add -A
# WHAT: Stages ALL changes (new, modified, deleted files)
# "-A" = All (equivalent to "git add ." + "git add -u")

# ─── Stage specific file ────────────────────────────────
git add users/models.py
# WHAT: Stages only this specific file

# ─── Commit changes ─────────────────────────────────────
git commit -m "feat: Add user authentication"
# WHAT: Creates a commit (snapshot) with a message
# "-m" = Message (inline, no editor opens)
# Convention: "feat:", "fix:", "docs:", "refactor:", "test:"

# ─── Add remote repository ──────────────────────────────
git remote add origin https://github.com/Logical-Coder/devcareer-micro.git
# WHAT: Links local repo to GitHub
# "origin" = Name for the remote (convention)
# URL = Your GitHub repository

# ─── Push to GitHub ──────────────────────────────────────
git push origin main
# WHAT: Uploads commits to GitHub
# "origin" = The remote name
# "main" = The branch name

# ─── Push for the first time (set upstream) ──────────────
git push -u origin main
# "-u" = Set upstream (next time just "git push" is enough)

# ─── View commit history ────────────────────────────────
git log --oneline -10
# WHAT: Shows last 10 commits in one-line format
# "--oneline" = Compact format
# "-10" = Last 10 commits
```

---

## 13. Testing Commands

```bash
# ─── Run all tests ───────────────────────────────────────
python -m pytest
# WHAT: Runs all test files matching test_*.py or *_test.py
# "-m pytest" = Run pytest as a module
# WHY: pytest is more powerful than Django's default test runner

# ─── Run with verbose output ─────────────────────────────
python -m pytest -v
# "-v" = Verbose (show each test name and result)

# ─── Run specific app tests ─────────────────────────────
python -m pytest users/
# WHAT: Only runs tests in the users/ directory

# ─── Run with code coverage ─────────────────────────────
python -m pytest --cov=. --cov-report=html
# "--cov=." = Measure coverage for current directory
# "--cov-report=html" = Generate HTML report in htmlcov/
# Open htmlcov/index.html in browser to see results

# ─── Run Django's built-in test runner ───────────────────
python manage.py test
# WHAT: Uses Django's test framework (unittest-based)
# WHY: Alternative to pytest, works without extra packages
```

---

## 14. Django Admin Commands

```bash
# ─── Create superuser ───────────────────────────────────
python manage.py createsuperuser
# WHAT: Creates an admin user for Django's admin panel
# Prompts for: username, email, password
# Access admin at: http://localhost:8000/admin/

# ─── Collect static files (production) ───────────────────
python manage.py collectstatic
# WHAT: Copies all static files to STATIC_ROOT directory
# WHY: In production, Nginx/CDN serves static files (not Django)

# ─── Open Django Python shell ────────────────────────────
python manage.py shell
# WHAT: Opens a Python shell with Django project loaded
# All models, settings, and utilities are available
# Example:
#   >>> from users.models import User
#   >>> User.objects.all()
#   >>> User.objects.count()

# ─── Flush database (DELETE ALL DATA) ────────────────────
python manage.py flush
# WHAT: Deletes ALL data from all tables
# WARNING: This is irreversible! Only use in development.
# Tables remain, but all rows are deleted.

# ─── Dump data to JSON ──────────────────────────────────
python manage.py dumpdata users --indent 2 > users_data.json
# WHAT: Exports all data from 'users' app to JSON
# "--indent 2" = Pretty print with 2-space indent
# "> users_data.json" = Write to file
# WHY: Backup data or transfer between environments

# ─── Load data from JSON ────────────────────────────────
python manage.py loaddata users_data.json
# WHAT: Imports data from JSON into the database
```

---

## 15. Database Shell Commands

```bash
# ─── Access PostgreSQL via Docker ────────────────────────
docker exec -it devcareer_db psql -U postgres -d devcareer
# WHAT: Opens PostgreSQL interactive terminal
# "-U postgres" = Connect as user "postgres"
# "-d devcareer" = Connect to database "devcareer"

# ─── Common PostgreSQL commands ──────────────────────────
\dt                      -- List all tables
\d users_user            -- Describe the 'users_user' table (columns, types)
\d+ users_user           -- Detailed table info (with size, description)
SELECT * FROM users_user; -- View all users
SELECT COUNT(*) FROM plans; -- Count subscription plans
\q                       -- Quit psql

# ─── Access Redis CLI via Docker ─────────────────────────
docker exec -it devcareer_redis redis-cli
# Common Redis commands:
KEYS *                   -- List all cached keys
GET "leaderboard:global" -- Get cached leaderboard
TTL "leaderboard:global" -- Time-to-live in seconds
FLUSHALL                 -- Delete ALL cached data
exit                     -- Quit redis-cli
```

---

## 16. Troubleshooting

```bash
# ─── Port already in use ─────────────────────────────────
# Error: "port is already allocated"
# Find what's using the port:
netstat -ano | findstr :5432      # Windows: Find PID using port 5432
taskkill /PID <PID_NUMBER> /F     # Kill the process
# OR change the port in docker-compose.yml (e.g., 5433:5432)

# ─── Module not found ───────────────────────────────────
# Error: "ModuleNotFoundError: No module named 'django'"
# Solution: Make sure virtual environment is activated:
venv\Scripts\activate
pip install -r requirements.txt

# ─── Migration errors ───────────────────────────────────
# Error: "django.db.utils.ProgrammingError: relation does not exist"
# Solution: Run migrations:
python manage.py makemigrations
python manage.py migrate
# If still broken, reset database:
docker compose down -v            # Delete database volume
docker compose up -d              # Restart with fresh database
python manage.py migrate          # Apply all migrations fresh
python manage.py seed_data        # Re-seed data

# ─── CORS errors in browser ─────────────────────────────
# Error: "Access-Control-Allow-Origin" header missing
# Solution: Make sure django-cors-headers is in INSTALLED_APPS
# and CORS_ALLOW_ALL_ORIGINS = True in development settings

# ─── Docker build fails ─────────────────────────────────
# Clear Docker cache and rebuild:
docker compose down -v
docker system prune -f            # Clean up unused containers/images
docker compose up --build -d      # Rebuild from scratch

# ─── Check Django settings module ────────────────────────
python -c "import os; print(os.environ.get('DJANGO_SETTINGS_MODULE', 'NOT SET'))"
# Should show: config.settings
# If not set: set DJANGO_SETTINGS_MODULE=config.settings
```

---

## 🎯 Quick Reference Card

| Task | Command |
|------|---------|
| Start everything (Docker) | `docker compose up --build -d` |
| Stop everything | `docker compose down` |
| Fresh database | `docker compose down -v && docker compose up --build -d` |
| Run migrations | `python manage.py makemigrations && python manage.py migrate` |
| Seed data | `python manage.py seed_data` |
| Start backend (local) | `python manage.py runserver` |
| Start frontend | `cd frontend && npm run dev` |
| Start Celery | `celery -A config worker -l info` |
| Django admin | `python manage.py createsuperuser` |
| Run tests | `python -m pytest -v` |
| Push to GitHub | `git add -A && git commit -m "msg" && git push origin main` |
