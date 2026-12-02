# Smart-School

Comprehensive quiz and educational platform backend built with Django REST Framework.

## 🚀 Quick Start

### 1. Setup Environment
```bash
# Create virtual environment
python -m venv venv

# Activate (Windows)
.\venv\Scripts\activate

# Activate (Linux/Mac)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Database Initialization
```bash
# Run migrations
python manage.py migrate

# Seed sample data (Grades, Modules, Questions, Users)
python manage.py populate_sample_data
```

### 3. Run Server
```bash
python manage.py runserver
```

---

## 🛠️ Operational Tools

### Sample Data Seeding
The command `populate_sample_data` creates:
- **Admin**: `admin` / `password123`
- **Student**: `student` / `password123`
- **Educational Hierarchy**: 3 Grades, 9 Modules, 36 SubModules.
- **Questions**: 10 MCQ questions per submodule (360 questions total).

### Smoke Tests
Verify core functionality (Auth, Quizzes, Permissions):
```bash
python manage.py test smoke_tests
```

### Health Check
Monitor server status:
`GET /backend/api/health/` -> `{"status": "ok"}`

---

## 📖 API Documentation
Detailed API contracts can be found in [API_CONTRACT.md](./API_CONTRACT.md).

### Core Endpoints:
- **Registration**: `POST /api/auth/register/`
- **Login**: `POST /api/auth/login/`
- **Grades**: `GET /api/courses/grades/`
- **Start Quiz**: `POST /api/quizzes/start/`
- **Submit Quiz**: `POST /api/quizzes/{id}/submit/`
- **Stats**: `GET /api/progress/stats/`

---

## 🔒 Security
- **JWT**: Tokens are returned in JSON and set in HTTP-only cookies for enhanced security and frontend flexibility.
- **Permissions**:
    - Public: Registration, Login.
    - Authenticated: Course navigation, Quizzes, Progress.
    - Admin-Only: Question management (`/api/questions/`).
