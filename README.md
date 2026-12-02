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

### 6. Database Session and Transaction Management

Exploration and implementation of SQLAlchemy's database interaction model:

- Engine versus Connection versus Session.
- Connection pooling and connection reuse.
- SQLAlchemy Identity Map.
- Unit of Work pattern.
- Session lifecycle and cleanup.
- Transaction boundaries.
- `add()`, `flush()`, `commit()`, `rollback()`, and `refresh()`.
- Failed transaction recovery.
- Session context managers.
- FastAPI dependency injection using `Depends()`.
- Resource management through yield-based dependencies.
- Understanding transaction ownership and database consistency.

### 7. Database Schema Management with Alembic

- Alembic initialization and project configuration.
- Integration of SQLAlchemy metadata with Alembic.
- ORM model registration for migration autogeneration.
- Environment-driven database configuration.
- Initial migration generation.
- Database table creation through migrations.
- Migration execution against Neon PostgreSQL.
- Migration revision verification.
- Schema consistency verification using `alembic check`.
- Understanding upgrade and downgrade operations.

The initial `students` table migration has been generated and successfully applied to PostgreSQL.

### 8. Database Engineering Concepts

The following database engineering concepts have been explored:

- ACID properties.
- Transaction isolation levels.
- Read Committed, Repeatable Read, and Serializable isolation.
- Dirty reads, non-repeatable reads, and phantom reads.
- PostgreSQL concurrency behaviour.
- Pessimistic locking using `SELECT FOR UPDATE`.
- Atomic conditional updates.
- Database-enforced integrity constraints.
- Connection pooling and Session lifecycle.
- Lazy loading and eager loading.
- `joinedload()` and `selectinload()`.
- N+1 query problem and ORM loading strategies.

### 9. Database-Backed API Endpoints

The API has transitioned from in-memory demonstration data to persistent PostgreSQL-backed queries.

| Method | Endpoint                 | Description                                              | Status      |
| ------ | ------------------------ | -------------------------------------------------------- | ----------- |
| GET    | `/`                      | API health and application information                   | Implemented |
| GET    | `/students`              | Retrieve students with optional filtering and pagination | Implemented |
| GET    | `/students/{student_id}` | Retrieve an individual student                           | Implemented |
| POST   | `/students`              | Create a student with database persistence               | In progress |

#### Student Listing

`GET /students` supports:

- Optional department filtering.
- Validated pagination parameters.
- Database-level `LIMIT` and `OFFSET`.
- Total record counting independent of pagination.
- ORM-to-Pydantic response serialization.

Example request:

```http
GET /students?department=Engineering&limit=10&offset=0
```

Example response structure:

```json
{
  "total": 25,
  "items": [],
  "limit": 10,
  "offset": 0
}
```

#### Individual Student Retrieval

`GET /students/{student_id}` supports:

- Database lookup using the student's primary key.
- SQLAlchemy `select()` queries.
- Pydantic response serialization.
- HTTP 404 handling when a student does not exist.

### 10. Persistence Verification

Database persistence has been verified through an independent Session workflow:

1. Create a SQLAlchemy Session.
2. Instantiate a Student ORM object.
3. Add the object to the Session.
4. Commit the transaction.
5. Close the first Session.
6. Create a second independent Session.
7. Retrieve the student from PostgreSQL.
8. Verify the persisted record.

This confirms that student records are persisted in PostgreSQL rather than existing only in application memory.

Database-level email uniqueness has also been verified through PostgreSQL constraint enforcement.

## Project Architecture

The project follows a modular `src/` layout.

```text
student-management-api/
│
├── src/
│   └── student_api/
│       ├── __init__.py
│       ├── main.py
│       ├── schemas.py
│       │
│       ├── core/
│       │   └── config.py
│       │
│       ├── db/
│       │   ├── base.py
│       │   ├── engine.py
│       │   └── session.py
│       │
│       └── models/
│           └── students.py
│
├── migrations/
│   ├── versions/
│   └── env.py
│
├── tests/
│
├── alembic.ini
├── .gitignore
├── .env
├── pyproject.toml
└── README.md
```

### Architectural Responsibilities

| Module               | Responsibility                                     |
| -------------------- | -------------------------------------------------- |
| `main.py`            | FastAPI application and API endpoints              |
| `schemas.py`         | Pydantic request and response models               |
| `core/config.py`     | Application settings and environment configuration |
| `db/base.py`         | SQLAlchemy Declarative Base                        |
| `db/engine.py`       | Database Engine and connection pool                |
| `db/session.py`      | Session factory and database dependency            |
| `models/students.py` | SQLAlchemy Student ORM model                       |
| `migrations/`        | Database schema versioning and migrations          |
| `tests/`             | Automated test suite                               |

## Getting Started

### Prerequisites

- Python 3.11 or newer
- PostgreSQL database
- Neon account or another accessible PostgreSQL instance
- Git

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
python -m pip install -e ".[dev]"
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://<username>:<password>@<host>/<database>?sslmode=require
```

Use the connection string supplied by your PostgreSQL provider.

Never commit `.env` or expose database credentials in source code.

### 5. Apply database migrations

```bash
alembic upgrade head
```

Check the current migration:

```bash
alembic current
```

Verify whether model changes require new migrations:

```bash
alembic check
```

### 6. Start the development server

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

## Learning Objectives

This project is being developed as a practical engineering exercise to build competence in:

- Python backend engineering.
- ASGI and HTTP request processing.
- REST API architecture and HTTP semantics.
- Pydantic validation and serialization.
- FastAPI dependency injection.
- SQLAlchemy ORM architecture.
- PostgreSQL database engineering.
- Database transactions and concurrency.
- Schema versioning and migrations.
- Persistent application architecture.
- Automated API testing.
- Backend service design and separation of concerns.

## Roadmap

### Completed

- [x] Python project setup and virtual environment.
- [x] FastAPI application initialization.
- [x] REST API fundamentals.
- [x] Path and query parameter validation.
- [x] Pydantic v2 request and response schemas.
- [x] Email validation and field constraints.
- [x] Custom HTTP exception handling.
- [x] Generic application exception handling.
- [x] Structured error responses and logging.
- [x] Centralized application configuration.
- [x] Neon PostgreSQL integration.
- [x] SQLAlchemy 2.x Engine and Session configuration.
- [x] SQLAlchemy Declarative Base and Student ORM model.
- [x] FastAPI database Session dependency.
- [x] Alembic initialization and migration configuration.
- [x] Initial database migration and schema verification.
- [x] Database persistence verification across independent Sessions.
- [x] ORM-to-Pydantic serialization.
- [x] Database-backed student retrieval.
- [x] Department filtering and pagination.
- [x] Total record counting for paginated results.

### In Progress

- [ ] Database-backed student creation.
- [ ] Transaction management in application services.
- [ ] Database integrity error handling.
- [ ] Duplicate email handling with HTTP 409.
- [ ] Service and repository separation.
- [ ] Automated API testing with Pytest and HTTPX.
- [ ] Comprehensive API verification using Bruno.

### Planned

- [ ] Complete CRUD operations.
- [ ] Authentication and authorization.
- [ ] Password hashing and JWT authentication.
- [ ] Asynchronous external API integration.
- [ ] Redis integration and caching.
- [ ] Background processing and job workflows.
- [ ] Production-oriented logging and observability.
- [ ] Backend integration and architecture review.
- [ ] Production deployment.

---

**Project Status:** Under active development.

**Current Focus:** Database-backed API implementation, transaction management, and automated testing.

This project is being built incrementally with an emphasis on understanding engineering decisions and developing the ability to design, implement, debug, and maintain production-oriented Python backend systems.
