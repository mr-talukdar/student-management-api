# Student Management API

A database-backed RESTful Student Management API built with **Python, FastAPI, Pydantic v2, SQLAlchemy 2.x, and PostgreSQL**.

This project is part of my hands-on journey into Python backend and AI engineering. It is being developed incrementally, with an emphasis on understanding backend architecture, REST API design, database engineering, ORM internals, transaction management, persistence, and production-oriented development practices.

The project currently implements a FastAPI application integrated with a Neon-hosted PostgreSQL database, using SQLAlchemy for ORM-based persistence and Alembic for database schema versioning.

## Tech Stack

### Core Backend

- **Python 3.11+** – Backend programming language
- **FastAPI** – REST API framework
- **Uvicorn** – ASGI server
- **Pydantic v2** – Request validation and response serialization
- **Pydantic Settings** – Application configuration and environment management

### Database and Persistence

- **PostgreSQL** – Relational database
- **Neon** – Serverless PostgreSQL hosting
- **SQLAlchemy 2.x** – ORM and database interaction
- **Psycopg 3** – PostgreSQL database adapter
- **Alembic** – Database schema migrations

### Development and Testing

- **Pytest** – Automated testing framework
- **HTTPX** – HTTP client for API testing
- **Bruno** – Manual API testing
- **pip** – Dependency management
- **Git** – Version control

## Features Implemented

### 1. Python Backend Foundations

- Modular Python project structure using the `src/` layout.
- Project metadata and dependency configuration through `pyproject.toml`.
- Virtual environment setup and isolated dependency management.
- FastAPI application initialization.
- RESTful resource-oriented endpoint design.
- Synchronous and asynchronous endpoint execution fundamentals.
- Understanding of ASGI, Uvicorn, request processing, and FastAPI's execution model.

### 2. Request Validation and Response Serialization

- Pydantic v2 request and response schemas.
- Email validation using `EmailStr`.
- Field-level validation using `Field`.
- Rejection of unexpected request fields using `extra="forbid"`.
- Response model enforcement through FastAPI's `response_model`.
- ORM-to-Pydantic serialization using `ConfigDict(from_attributes=True)`.
- Collection serialization using Pydantic model validation and list comprehensions.
- Timezone-aware datetime handling.

### 3. Application Configuration

- Centralized configuration using Pydantic Settings.
- Environment variable loading from `.env`.
- Sensitive configuration management using `SecretStr`.
- Separation of application settings from database infrastructure configuration.
- Database credentials kept outside application source code.

### 4. Error Handling and Logging

- Custom FastAPI HTTP exception handler.
- Generic application exception handler.
- Consistent JSON error response structure.
- Appropriate HTTP status code handling.
- Server-side logging of unhandled exceptions.
- Preservation of HTTP exception response headers.
- Separation of internal exception details from client-facing error messages.

Example error response:

```json
{
  "success": false,
  "error": {
    "code": "INTERNAL_SERVER_ERROR",
    "message": "An internal server error occurred"
  }
}
```

### 5. PostgreSQL and SQLAlchemy Integration

- Neon PostgreSQL database provisioning and connectivity.
- PostgreSQL integration through Psycopg 3.
- SQLAlchemy 2.x Engine configuration.
- Database connection pooling.
- Connection pool configuration using:
  - `pool_size`
  - `max_overflow`
  - `pool_pre_ping`
  - `pool_timeout`
  - `pool_recycle`
- SQLAlchemy Session factory configuration.
- Session lifecycle management.
- Declarative ORM model configuration using `DeclarativeBase`.
- Typed ORM attributes using `Mapped` and `mapped_column`.
- Database primary keys and auto-incrementing identifiers.
- Database-level unique constraints.
- Server-generated timestamps using PostgreSQL defaults.

### 6. Database
