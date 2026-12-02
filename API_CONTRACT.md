# API Contract - Grade Gain (Complete)

## 1. Authentication & Registration

### Register
- **URL**: `/api/auth/register/`
- **Method**: `POST`
- **Request Body**:
  ```json
  {
    "username": "...",
    "name": "...",
    "password": "...",
    "confirm_password": "..."
  }
  ```
- **Response (201 Created)**: Returns user object + JWT tokens + sets cookies.

### Login / Logout / Verify
- (Existing endpoints preserved as documented in previous report)

---

## 2. Course Navigation (Read-Only)

### List Grades
- **URL**: `/api/courses/grades/`
- **Method**: `GET`
- **Response**: Paginated list with `modules_count`.

### List Modules by Grade
- **URL**: `/api/courses/grades/{id}/modules/`
- **Method**: `GET`
- **Response**: List of modules with `submodules`, `submodules_count`, and nested submodule details.

### List SubModules by Module
- **URL**: `/api/courses/modules/{id}/submodules/`
- **Method**: `GET`
- **Response**: List of submodules with `questions_count`.

---

## 3. Quiz Engine

### Start Quiz
- **URL**: `/api/quizzes/start/`
- **Method**: `POST`
- **Input**:
  ```json
  {
    "submodule_id": 1,
    "question_count": 10
  }
  ```
- **Response**:
  ```json
  {
    "quiz_id": 123,
    "questions": [
      {
        "id": 1,
        "title": "...",
        "choices": [{"id": 1, "text": "..."}, ...]
      }
    ]
  }
  ```

### Submit Quiz
- **URL**: `/api/quizzes/{quiz_id}/submit/`
- **Method**: `POST`
- **Input**:
  ```json
  {
    "answers": [
      {"question_id": 1, "selected_choice_ids": [10, 11]}
    ]
  }
  ```
- **Response (Detailed Results)**:
  ```json
  {
    "score": 10,
    "percentage": 100,
    "correct_count": 10,
    "wrong_count": 0,
    "questions": [...]
  }
  ```

---

## 4. Progress & History

### Stats
- **URL**: `/api/progress/stats/`
- **Method**: `GET`
- **Response**: Breakdown by Grade and Module including accuracy rates.

### History
- **URL**: `/api/progress/history/`
- **Method**: `GET` (Paginated)
- **Response**: List of completed quiz attempts with results.

---

## 5. Question Management (Admin)
- **Base URL**: `/api/questions/`
- **Methods**: `GET`, `POST`, `PATCH`, `DELETE`
- **Note**: Requires `IsAdminUser`. Supports `?submodule_id=X` filter.
