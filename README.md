# Student Management API

A database-backed RESTful Student Management API built with **Python, FastAPI, Pydantic v2, SQLAlchemy 2.x, PostgreSQL, and Redis**.

This project is part of my hands-on journey into Python backend and AI engineering. It is being developed incrementally, with an emphasis on understanding backend architecture, REST API design, database engineering, ORM internals, transaction management, persistence, and production-oriented development practices.

The project currently implements a FastAPI application integrated with a Neon-hosted PostgreSQL database for persistence and Redis for caching, using SQLAlchemy for ORM-based database access and Alembic for schema versioning.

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

### Caching

- **Redis** – Async cache for student listings, with per-query cache keys and stampede protection.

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
| POST   | `/students`              | Create a student with database persistence               | Implemented |

#### Student Listing

`GET /students` supports:

- Optional department filtering.
- Validated pagination parameters.
- Database-level `LIMIT` and `OFFSET`.
- Total record counting independent of pagination.
- ORM-to-Pydantic response serialization.
- Redis caching for department and pagination combinations, with a five-minute cache lifetime.
- A Redis lock to coordinate concurrent cache misses; waiting requests recheck the cache, and use the database if Redis fails or the lock wait expires.
- Cache invalidation after a student is successfully created.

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

## System Design

The application uses a layered request path: HTTP requests enter through Uvicorn and FastAPI, route handlers validate data with Pydantic, and database work is performed through SQLAlchemy Sessions. Authentication is shared by the protected student endpoints, while Alembic manages schema changes separately from normal API requests.

### System Connection Diagram

```mermaid
flowchart TB
    Clients["API clients<br/>Swagger UI, Bruno, HTTP clients"]
    Uvicorn["Uvicorn<br/>ASGI server"]
    App["FastAPI application<br/>OpenAPI, routes, exception handlers"]
    Settings["Pydantic Settings"]
    Environment["Environment variables / .env"]

    Clients -->|"HTTP / JSON"| Uvicorn
    Uvicorn --> App
    Environment --> Settings

    subgraph API["API layer"]
        AuthRouter["Authentication router<br/>/auth/register, /auth/login"]
        StudentRouter["Student router<br/>GET /students, GET /students/{id}, POST /students"]
        RequestSchemas["Pydantic request schemas<br/>validation"]
        ResponseSchemas["Pydantic response schemas<br/>serialization"]
        ErrorHandlers["HTTP and unhandled exception handlers"]
    end

    App --> AuthRouter
    App --> StudentRouter
    App --> ErrorHandlers
    AuthRouter --> RequestSchemas
    StudentRouter --> RequestSchemas
    AuthRouter --> ResponseSchemas
    StudentRouter --> ResponseSchemas

    subgraph Authentication["Authentication and authorization"]
        UserService["User creation service"]
        AuthService["Login service"]
        StudentService["Student creation service"]
        PasswordSecurity["Password hashing<br/>and verification"]
        Bearer["OAuth2 bearer-token dependency"]
        TokenSecurity["JWT creation and validation"]
        CurrentUser["Current-user dependency<br/>loads active user"]
        RoleGuard["Role guard<br/>admin required for student creation"]
    end

    AuthRouter --> UserService
    AuthRouter --> AuthService
    AuthService -->|"signs token using"| TokenSecurity
    TokenSecurity -->|"signed token"| AuthService
    AuthService -->|"token response"| AuthRouter
    UserService --> PasswordSecurity
    AuthService --> PasswordSecurity
    StudentRouter --> Bearer
    Bearer --> TokenSecurity
    TokenSecurity --> CurrentUser
    CurrentUser -->|"authenticated user"| StudentRouter
    StudentRouter -->|"POST /students"| RoleGuard
    RoleGuard --> CurrentUser
    StudentRouter --> StudentService
    Settings -->|"JWT secret, issuer, audience, expiry"| TokenSecurity

    subgraph Persistence["Runtime persistence"]
        GetDB["get_db dependency<br/>opens Session and closes it after request"]
        SessionFactory["SQLAlchemy Session factory"]
        DbSession["Request-scoped SQLAlchemy Session"]
        Engine["SQLAlchemy Engine<br/>pool_size=5, max_overflow=5"]
        Driver["Psycopg 3 driver"]
        Database[("Neon PostgreSQL<br/>users and students tables")]
        UserModel["User ORM model"]
        StudentModel["Student ORM model"]
    end

    subgraph Caching["Runtime cache"]
        RedisDependency["get_redis_client dependency"]
        RedisClient["Async Redis client"]
        RedisStore[("Redis cache")]
    end

    AuthRouter --> GetDB
    StudentRouter --> GetDB
    CurrentUser --> GetDB
    GetDB --> SessionFactory --> DbSession --> Engine --> Driver --> Database
    StudentRouter --> RedisDependency --> RedisClient --> RedisStore
    Settings -->|"REDIS_URL"| RedisClient
    AuthRouter -->|"passes Session"| UserService
    AuthRouter -->|"passes Session"| AuthService
    StudentRouter -->|"passes Session"| StudentService
    StudentRouter -->|"GET queries"| DbSession
    UserService --> DbSession
    AuthService --> DbSession
    StudentService --> DbSession
    StudentService -->|"invalidates student-list keys"| RedisClient
    CurrentUser -->|"user lookup"| DbSession
    UserModel -. "mapped table" .-> Database
    StudentModel -. "mapped table" .-> Database
    UserService --> UserModel
    AuthService --> UserModel
    StudentRouter --> StudentModel
    StudentService --> StudentModel
    Settings -->|"database URL"| Engine

    subgraph SchemaManagement["Schema management (separate from API requests)"]
        Alembic["Alembic CLI"]
        MigrationEnv["migrations/env.py"]
        Revisions["Versioned migration scripts"]
        Metadata["SQLAlchemy Base metadata"]
    end

    Alembic --> MigrationEnv
    MigrationEnv --> Revisions
    MigrationEnv --> Metadata
    Metadata --> UserModel
    Metadata --> StudentModel
    Settings -->|"database URL"| MigrationEnv
    MigrationEnv -->|"schema DDL / migrations"| Database

    Tests["Pytest + FastAPI TestClient"]
    Tests -->|"HTTP-level tests"| App
    Tests -. "dependency overrides / mocks" .-> GetDB
```

### Request and Data Flows

1. **Application startup:** Uvicorn imports `student_api.main:app`. Pydantic Settings reads configuration from environment variables (and `.env` for local development). The database URL configures the SQLAlchemy Engine and pool; JWT settings configure token signing and validation.
2. **Register:** `POST /auth/register` validates a `UserCreate` payload, the user-creation service hashes the password, and SQLAlchemy persists a `User`. Duplicate-email integrity violations are translated into HTTP 409.
3. **Login:** `POST /auth/login` validates credentials, looks up the user, verifies (and can upgrade) the stored password hash, then returns a signed JWT in an OAuth2-style token response.
4. **Protected student requests:** The bearer dependency extracts the access token. JWT validation and a database lookup identify an active user. Student reads require authentication; `POST /students` additionally checks for the `admin` role.
5. **Student persistence:** List and detail handlers issue SQLAlchemy `select()` queries. Student creation delegates to the student-creation service, which commits the transaction and translates duplicate-email conflicts into HTTP 409. `get_db` closes each Session after the request.
6. **Schema changes:** Alembic loads the SQLAlchemy model metadata and versioned migration scripts, then applies schema changes to PostgreSQL. Migrations are run as a separate CLI workflow, not during API request handling.
7. **Redis caching:** `GET /students` reads and writes paginated results in Redis. A short-lived per-query lock coordinates cache misses; successful student creation invalidates the student-list cache.
8. **Testing:** Pytest uses FastAPI's `TestClient` to exercise routes. Tests override dependencies and use database mocks so the route and authentication behavior can be checked without requiring a live PostgreSQL instance.

### Package Responsibilities

| Package / file | Responsibility |
| --- | --- |
| `src/student_api/main.py` | Creates the FastAPI app, registers routers, and defines exception handlers. |
| `src/student_api/routers/` | Defines authentication and student HTTP endpoints and connects request handling to dependencies and services. |
| `src/student_api/schemas/` | Defines Pydantic request, response, and JWT claim models. |
| `src/student_api/services/` | Implements user creation, login, and student creation workflows. |
| `src/student_api/auth/` | Provides password hashing, JWT operations, and current-user / role dependencies. |
| `src/student_api/models/` | Defines SQLAlchemy `User` and `Student` ORM models. |
| `src/student_api/db/` | Defines the SQLAlchemy base, Engine, Session factory, and request-scoped database dependency. |
| `src/student_api/core/config.py` | Loads application settings from the environment and local `.env` file. |
| `migrations/` | Contains Alembic configuration, environment setup, and versioned schema migrations. |
| `tests/` | Contains route, authentication, and password-security tests. |

## Getting Started

### Prerequisites

- Python 3.11 or newer
- PostgreSQL database
- Neon account or another accessible PostgreSQL instance
- Redis server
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
SIGNING_SECRET=<long-random-secret>
JWT_ALGORITHM=HS256
JWT_ISSUER=student-management-api
JWT_AUDIENCE=student-management-api-clients
ACCESS_TOKEN_EXPIRE_MINUTES=30
REDIS_URL=redis://localhost:6379/0
```

Use the connection strings supplied by your PostgreSQL and Redis providers. The application pings Redis during startup, so the configured Redis service must be reachable.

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
- [x] Database-backed student creation with transaction handling.
- [x] Database integrity error handling and duplicate-email HTTP 409 responses.
- [x] Department filtering and pagination.
- [x] Total record counting for paginated results.
- [x] Authentication and role-based authorization.
- [x] Password hashing and JWT authentication.
- [x] Automated API route and authentication tests with Pytest.
- [x] Redis client lifecycle and application health check.
- [x] Redis caching for paginated student listings, including stampede protection and cache invalidation after student creation.

### In Progress

- [ ] Service and repository separation.
- [ ] Comprehensive API verification using Bruno.

### Planned

- [ ] Complete CRUD operations.
- [ ] Asynchronous external API integration.
- [ ] Background processing and job workflows.
- [ ] Production-oriented logging and observability.
- [ ] Backend integration and architecture review.
- [ ] Production deployment.

---

**Project Status:** Under active development.

**Current Focus:** Expanding CRUD operations and validating API behavior with automated tests and Bruno.

This project is being built incrementally with an emphasis on understanding engineering decisions and developing the ability to design, implement, debug, and maintain production-oriented Python backend systems.
