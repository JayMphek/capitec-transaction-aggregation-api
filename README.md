# Capitec Transaction Aggregation API

A production-grade FastAPI backend for aggregating and analyzing customer financial transactions with JWT authentication, PostgreSQL database, and Docker deployment.

![Python](https://img.shields.io/badge/Python-3.11-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.104-green.svg)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-blue.svg)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-Supabase-blue.svg)
![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)

---

## 📋 Table of Contents

1. [Introduction](#-introduction)
2. [Architecture](#-architecture)
3. [Prerequisites](#-prerequisites)
4. [Environment Variables](#-environment-variables)
5. [Supabase Setup](#-supabase-setup)
6. [Local Development](#-local-development)
7. [Docker Deployment](#-docker-deployment)
8. [Database Migrations](#-database-migrations)
9. [API Documentation](#-api-documentation)
10. [Project Structure](#-project-structure)

---

## 💡 Introduction

The **Capitec Transaction Aggregation API** is a production-ready backend system that:

- **Aggregates** financial transactions from multiple sources
- **Secures** endpoints with JWT authentication
- **Stores** data in PostgreSQL (Supabase)
- **Provides** RESTful API for transaction analytics
- **Deploys** easily with Docker

### Key Features

- ✅ JWT-based authentication (register/login)
- ✅ User-scoped transactions
- ✅ SQLAlchemy 2.0 ORM
- ✅ Alembic database migrations
- ✅ Filtering and pagination
- ✅ Transaction summaries and analytics
- ✅ Docker containerization
- ✅ Production-ready code structure

---

## 🏗️ Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │ HTTP/HTTPS
       ▼
┌─────────────────┐
│   FastAPI App   │
│  (Port 8000)    │
└──────┬──────────┘
       │
       ├──► JWT Auth
       │
       ├──► SQLAlchemy ORM
       │
       ▼
┌─────────────────┐
│  Supabase       │
│  PostgreSQL     │
└─────────────────┘
```

---

## 📦 Prerequisites

- **Python 3.11+** (for local development)
- **Docker & Docker Compose** (for containerized deployment)
- **Supabase Account** (for PostgreSQL database)
- **Git** (for cloning the repository)

---

## 🔐 Environment Variables

Create a `.env` file in the project root with the following variables:

```env
# Database Configuration
# Get this from Supabase: Project Settings -> Database -> Connection string
# Format: postgresql+psycopg2://USER:PASSWORD@HOST:5432/DATABASE
DATABASE_URL=postgresql+psycopg2://postgres:your_password@db.your_project.supabase.co:5432/postgres

# JWT Authentication
# Generate a secure random string (e.g., using: openssl rand -hex 32)
JWT_SECRET_KEY=your-secret-key-change-this-in-production-minimum-32-characters
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

# Application Settings
ENVIRONMENT=production
```

**⚠️ Important:** Never commit the `.env` file to version control. Use `.env.example` as a template.

---

## 🗄️ Supabase Setup

### Step 1: Create a Supabase Project

1. Go to [supabase.com](https://supabase.com)
2. Sign up or log in
3. Click "New Project"
4. Fill in project details:
   - **Name**: Your project name
   - **Database Password**: Choose a strong password (save it!)
   - **Region**: Choose closest to your users

### Step 2: Get Database Connection String

1. In your Supabase project, go to **Settings** → **Database**
2. Scroll to **Connection string**
3. Select **URI** format
4. Copy the connection string
5. Replace `[YOUR-PASSWORD]` with your database password
6. Add `+psycopg2` after `postgresql`: `postgresql+psycopg2://...`
7. Add this to your `.env` file as `DATABASE_URL`

### Step 3: Run Database Migrations

After setting up your database URL, run migrations to create tables:

```bash
# Install dependencies (if not using Docker)
pip install -r requirements.txt

# Run migrations
alembic upgrade head
```

---

## 💻 Local Development

### Step 1: Clone the Repository

```bash
git clone <repository-url>
cd capitec-transaction-aggregation-api
```

### Step 2: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment

1. Copy `.env.example` to `.env` (if it exists) or create `.env`
2. Add your Supabase `DATABASE_URL` and `SECRET_KEY`

### Step 5: Run Database Migrations

```bash
alembic upgrade head
```

### Step 6: Start the Development Server

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

---

## 🐳 Docker Deployment

### Build and Run with Docker

```bash
# 1. Build the Docker image
docker build -t capitec-transaction-api .

# 2. Run the container with environment variables
docker run -d \
  --name transaction-api \
  -p 8000:8000 \
  --env-file .env \
  capitec-transaction-api
```

### Using Docker Compose

Create a `docker-compose.yml` file (or update the existing one):

```yaml
version: '3.8'

services:
  api:
    build: .
    ports:
      - "8000:8000"
    env_file:
      - .env
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "python", "-c", "import requests; requests.get('http://localhost:8000/')"]
      interval: 30s
      timeout: 10s
      retries: 3
```

Then run:

```bash
docker-compose up -d
```

### Run Migrations in Docker

```bash
# Run migrations inside the container
docker exec -it transaction-api alembic upgrade head
```

---

## 🔄 Database Migrations

### Create a New Migration

```bash
# Auto-generate migration from model changes
alembic revision --autogenerate -m "Description of changes"

# Create empty migration
alembic revision -m "Description of changes"
```

### Apply Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Rollback to specific revision
alembic downgrade <revision_id>
```

### Initial Migration

The initial migration creates the `users` and `transactions` tables. Run it after setting up your database:

```bash
alembic upgrade head
```

---

## 📚 API Documentation

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
```

#### Login
```http
POST /auth/token
Content-Type: application/x-www-form-urlencoded

email=user@example.com&password=securepassword123
```

Returns:
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

### Protected Endpoints

All transaction endpoints require authentication. Include the token in the Authorization header:

```http
Authorization: Bearer <your_access_token>
```

#### Get Transactions
```http
GET /api/v1/transactions?category=Groceries&limit=50&offset=0
Authorization: Bearer <token>
```

Query Parameters:
- `category`: Filter by category (optional)
- `start_date`: ISO format date (optional)
- `end_date`: ISO format date (optional)
- `min_amount`: Minimum amount (optional)
- `max_amount`: Maximum amount (optional)
- `limit`: Results limit (default: 100, max: 1000)
- `offset`: Pagination offset (default: 0)

#### Get Transaction Summary
```http
GET /api/v1/summary?start_date=2024-01-01T00:00:00&end_date=2024-12-31T23:59:59
Authorization: Bearer <token>
```

#### Get Category Breakdown
```http
GET /api/v1/categories?start_date=2024-01-01T00:00:00
Authorization: Bearer <token>
```

#### Get Monthly Trends
```http
GET /api/v1/trends?months=6
Authorization: Bearer <token>
```

### Interactive API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc

---

## 📁 Project Structure

```
capitec-transaction-aggregation-api/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application and routes
│   ├── db.py                # Database connection and session
│   ├── models.py            # SQLAlchemy ORM models
│   ├── schemas.py           # Pydantic schemas
│   ├── auth.py              # JWT authentication
│   └── crud.py              # Database CRUD operations
├── alembic/
│   ├── versions/            # Migration files
│   ├── env.py               # Alembic environment
│   └── script.py.mako       # Migration template
├── alembic.ini              # Alembic configuration
├── Dockerfile               # Docker image definition
├── docker-compose.yml       # Docker Compose configuration
├── requirements.txt         # Python dependencies
├── .env.example             # Environment variables template
└── README.md                # This file
```

---

## 🚀 Deployment Guide

### Deploy to VPS/Cloud Server

1. **SSH into your server**
   ```bash
   ssh user@your-server-ip
   ```

2. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd capitec-transaction-aggregation-api
   ```

3. **Set up environment variables**
   ```bash
   nano .env
   # Add your DATABASE_URL and SECRET_KEY
   ```

4. **Build and run with Docker**
   ```bash
   docker build -t capitec-transaction-api .
   docker run -d --name api -p 8000:8000 --env-file .env capitec-transaction-api
   ```

5. **Run migrations**
   ```bash
   docker exec -it api alembic upgrade head
   ```

6. **Set up reverse proxy (Nginx)**
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
       }
   }
   ```

7. **Set up SSL with Let's Encrypt**
   ```bash
   sudo certbot --nginx -d your-domain.com
   ```

---

## 🧪 Testing

### Manual Testing

Use the interactive API docs at http://localhost:8000/api/docs to test endpoints.

### Example: Register and Login

1. **Register a user**:
   ```bash
   curl -X POST "http://localhost:8000/auth/register" \
     -H "Content-Type: application/json" \
     -d '{"email": "test@example.com", "password": "testpass123"}'
   ```

2. **Login**:
   ```bash
   curl -X POST "http://localhost:8000/auth/token" \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "email=test@example.com&password=testpass123"
   ```

3. **Get transactions** (use token from login):
   ```bash
   curl -X GET "http://localhost:8000/api/v1/transactions" \
     -H "Authorization: Bearer YOUR_TOKEN_HERE"
   ```

---

## 🔒 Security Best Practices

1. **Never commit `.env` files** - Use `.env.example` as a template
2. **Use strong SECRET_KEY** - Generate with `openssl rand -hex 32`
3. **Use HTTPS in production** - Set up SSL/TLS certificates
4. **Limit CORS origins** - Update `allow_origins` in `main.py`
5. **Use environment-specific configs** - Different settings for dev/staging/prod
6. **Regular security updates** - Keep dependencies updated

---

## 📝 License

This project is open source and available under the MIT License.

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

---

## 📧 Support

For issues and questions, please open an issue on the GitHub repository.

---

**Built with ❤️ using FastAPI, SQLAlchemy, and Supabase**
