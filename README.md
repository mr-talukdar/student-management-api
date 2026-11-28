# Student Management API

A RESTful Student Management API built with Python, FastAPI, Pydantic v2, and Uvicorn.

This project is part of my Applied AI and Agentic AI Engineering learning roadmap. Its purpose is to develop practical Python backend engineering skills through building, testing, and progressively improving a REST API.

## Technology Stack

- Python 3.11+
- FastAPI
- Pydantic v2
- Uvicorn
- Pytest
- HTTPX

## Project Structure

```text
student-management-api/
├── src/
│   └── student_api/
│       ├── __init__.py
│       └── main.py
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

### 3. Activate the environment

Linux / macOS:

```bash
source .venv/bin/activate
```

Windows:

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -e ".[dev]"
```

### 5. Run the development server

```bash
uvicorn student_api.main:app --reload
```

The API will be available at:

http://127.0.0.1:8000

## API Documentation

FastAPI automatically generates interactive API documentation.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI Schema: http://127.0.0.1:8000/openapi.json

## Running Tests

```bash
pytest
```

## Learning Objectives

- Understand ASGI and Python backend architecture.
- Build RESTful APIs using FastAPI.
- Implement request and response validation using Pydantic.
- Understand HTTP methods, status codes, and API design.
- Implement dependency injection.
- Generate OpenAPI documentation.
- Write automated API tests using pytest and HTTPX.

## Project Status

Early development.

The API is being developed incrementally, with an emphasis on modular architecture, maintainability, validation, and automated testing.

## License

MIT

```

```
