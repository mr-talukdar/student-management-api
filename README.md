# Student Management API

A RESTful Student Management API built with **Python, FastAPI, Pydantic v2, and Uvicorn**.

This project is part of my hands-on journey into Python backend engineering. It focuses on REST API design, request validation, response serialization, HTTP exception handling, and application architecture.

## Tech Stack

- **Python 3.11+**
- **FastAPI** – API framework
- **Pydantic v2** – Request validation and response serialization
- **Uvicorn** – ASGI server
- **Pytest** – Testing framework
- **HTTPX** – HTTP client for API testing
- **Bruno** – Manual API testing

## Features Implemented

### API Fundamentals

- RESTful resource-oriented endpoints
- HTTP methods and status code handling
- Path and query parameter validation
- Pagination parameters with validation constraints

### Data Validation

- Pydantic request and response models
- Email validation using `EmailStr`
- Field-level validation using `Field`
- Rejection of unexpected request fields
- UUID-based student identifiers
- Timezone-aware timestamps

### Error Handling

- Custom HTTP exception handler
- Generic application exception handler
- Consistent JSON error response structure
- Appropriate HTTP status codes
- Server-side exception logging
- Preservation of HTTP exception response headers

### API Testing

- Manual endpoint testing using Bruno
- Validation of successful and unsuccessful requests
- Testing of HTTP 404 and HTTP 500 responses

## Project Structure

```text
student-management-api/
├── src/
│   └── student_api/
│       ├── __init__.py
│       ├── main.py
│       └── schemas.py
├── tests/
├── .gitignore
├── pyproject.toml
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone <repository-url>
cd student-management-api
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -e ".[dev]"
```

### 4. Start the development server

```bash
uvicorn student_api.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

## API Documentation

FastAPI automatically generates interactive API documentation.

| Resource       | URL                                |
| -------------- | ---------------------------------- |
| Swagger UI     | http://127.0.0.1:8000/docs         |
| ReDoc          | http://127.0.0.1:8000/redoc        |
| OpenAPI Schema | http://127.0.0.1:8000/openapi.json |

## API Endpoints

| Method | Endpoint                 | Description                         |
| ------ | ------------------------ | ----------------------------------- |
| GET    | `/`                      | API health/message endpoint         |
| GET    | `/students`              | Retrieve student listing parameters |
| GET    | `/students/{student_id}` | Retrieve a student                  |
| POST   | `/students`              | Create a student                    |

**Note:** Student data is currently managed using in-memory demonstration data. Persistent database storage and complete CRUD functionality are planned for subsequent development.

## Error Response Format

The API uses a consistent error response structure.

Example:

```json
{
  "success": false,
  "error": {
    "code": "INTERNAL_SERVER_ERROR",
    "message": "An internal server error occurred"
  }
}
```

Supported HTTP error scenarios include:

| Status | Description           |
| ------ | --------------------- |
| 400    | Bad Request           |
| 401    | Unauthorized          |
| 403    | Forbidden             |
| 404    | Not Found             |
| 409    | Conflict              |
| 422    | Unprocessable Entity  |
| 500    | Internal Server Error |

## Learning Objectives

This project is being developed incrementally to explore:

- Python backend engineering
- ASGI and asynchronous request processing
- REST API architecture
- Pydantic validation
- HTTP semantics and exception handling
- Data structures and performance considerations
- Automated API testing
- Database integration and persistence

## Roadmap

- [x] FastAPI project setup
- [x] REST fundamentals
- [x] Request and response validation
- [x] HTTP exception handling
- [x] Custom error responses
- [ ] Complete CRUD operations
- [ ] Service and repository separation
- [ ] Automated API testing
- [ ] Database integration
- [ ] Authentication and authorization
- [ ] Production deployment

---

**Status:** Under active development.
