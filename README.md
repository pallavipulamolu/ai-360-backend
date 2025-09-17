# InternMatch Backend API

FastAPI backend for the InternMatch platform - an AI-powered internship recommendation system.

## Features

- **User Authentication**: JWT-based authentication with signup/signin
- **Profile Management**: Complete user profiles with professional links and interests
- **Role-based Access**: Student and admin roles with appropriate permissions
- **Database Integration**: SQLAlchemy ORM with SQLite/PostgreSQL support
- **API Documentation**: Automatic OpenAPI/Swagger documentation
- **CORS Support**: Configured for frontend integration

## Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI application
│   ├── core/
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration settings
│   │   ├── database.py         # Database connection
│   │   └── security.py         # JWT and password utilities
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py             # User database model
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── user.py             # Pydantic schemas
│   └── api/
│       ├── __init__.py
│       ├── dependencies.py     # Authentication dependencies
│       └── v1/
│           ├── __init__.py
│           ├── auth.py         # Authentication endpoints
│           └── users.py        # User management endpoints
├── requirements.txt            # Python dependencies
├── env.example                 # Environment variables template
└── run.py                     # Development server runner
```

## Installation

1. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   cp env.example .env
   # Edit .env with your MongoDB configuration
   ```

4. **Test MongoDB connection**:
   ```bash
   python test_connection.py
   ```

5. **Run the development server**:
   ```bash
   # Option 1: Simple startup script
   python start_server.py
   
   # Option 2: Direct uvicorn command
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   
   # Option 3: Using run.py
   python run.py
   ```

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - User login
- `POST /api/v1/auth/login-form` - OAuth2 form login
- `GET /api/v1/auth/me` - Get current user info
- `POST /api/v1/auth/logout` - User logout
- `GET /api/v1/auth/verify-token` - Verify JWT token

### User Management
- `GET /api/v1/users/me` - Get current user profile
- `PUT /api/v1/users/me` - Update user profile
- `POST /api/v1/users/me/complete-profile` - Complete profile setup
- `GET /api/v1/users/me/profile-status` - Get profile completion status
- `GET /api/v1/users/` - Get all users (admin only)
- `GET /api/v1/users/{user_id}` - Get user by ID (admin only)
- `DELETE /api/v1/users/{user_id}` - Delete user (admin only)

## Configuration

The application uses environment variables for configuration. Copy `env.example` to `.env` and modify as needed:

```env
# Database
DATABASE_URL=sqlite:///./internmatch.db

# JWT Settings
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS Settings
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080

# Environment
ENVIRONMENT=development
```

## Database

The application uses MongoDB with PyMongo driver for database operations.

### MongoDB Configuration
- **Database Name**: `ai360`
- **Collection**: `users`
- **Connection**: MongoDB Atlas (cloud) or local MongoDB instance

### User Document Fields
- Basic info: `_id`, `email`, `name`, `phone`, `location`, `bio`
- Authentication: `hashed_password`, `role`, `is_active`, `is_verified`
- Professional links: `github_url`, `linkedin_url`, `codechef_url`, `leetcode_url`, `hackerrank_url`, `portfolio_url`
- Preferences: `interests`, `domains`, `work_areas`, `preferred_locations`, `work_type`
- Skills & Projects: `skills`, `projects`, `resume_path`
- Timestamps: `created_at`, `updated_at`, `last_login`

## Development

### Running the Server
```bash
# Development with auto-reload
python run.py

# Or using uvicorn directly
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### API Documentation
Once the server is running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Testing Endpoints

#### Register a new user:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "name": "John Doe",
    "password": "password123",
    "role": "student"
  }'
```

#### Login:
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "student@example.com",
    "password": "password123"
  }'
```

#### Complete profile:
```bash
curl -X POST "http://localhost:8000/api/v1/users/me/complete-profile" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "github_url": "https://github.com/johndoe",
    "linkedin_url": "https://linkedin.com/in/johndoe",
    "interests": ["Web Development", "Machine Learning"],
    "domains": ["Technology", "Healthcare"],
    "work_areas": ["Frontend Development", "Data Science"],
    "skills": ["JavaScript", "Python", "React"],
    "bio": "Passionate developer looking for internship opportunities"
  }'
```

## Production Deployment

For production deployment:

1. Set `ENVIRONMENT=production` in your environment variables
2. Use a production database (PostgreSQL recommended)
3. Set a strong `SECRET_KEY`
4. Configure proper CORS origins
5. Use a production ASGI server like Gunicorn with Uvicorn workers

```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```
