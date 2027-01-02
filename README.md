# Task Manager API

A RESTful Task Management API built with **Python, FastAPI and PostgreSQL**, featuring JWT-based authentication, user-specific task management, database migrations, automated testing and Docker containerization.

## Features

- **User Authentication:** User registration and login using JWT access tokens.
- **Password Security:** Secure password hashing and verification using Argon2.
- **Task Management:** Create, retrieve, update, partially update and delete tasks.
- **User Ownership:** Users can access and manage only their own tasks.
- **Filtering:** Filter tasks by status and priority.
- **Sorting:** Sort tasks by ID, title, priority, status or due date.
- **Pagination:** Retrieve tasks using configurable skip and limit parameters.
- **Input Validation:** Request validation and response serialization using Pydantic.
- **Database Migrations:** Schema versioning and migration management using Alembic.
- **Automated Testing:** API and authentication tests using Pytest.
- **Containerization:** Docker and Docker Compose support for running the application and PostgreSQL.

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.10 |
| Backend Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Data Validation | Pydantic |
| Authentication | JWT (PyJWT) |
| Password Hashing | Argon2 |
| Testing | Pytest, FastAPI TestClient |
| Containerization | Docker, Docker Compose |
| Version Control | Git, GitHub |

## Project Structure

```text
task_management/
│
├── app/
│   ├── __init__.py
│   ├── database.py
│   ├── main.py
│   ├── models.py
│   ├── schemas.py
│   └── security.py
│
├── alembic/
│   ├── versions/
│   └── env.py
│
├── tests/
│   ├── conftest.py
│   ├── test_auth.py
│   ├── test_basic.py
│   └── test_tasks.py
│
├── .dockerignore
├── .gitignore
├── alembic.ini
├── docker-compose.yml
├── Dockerfile
├── pytest.ini
├── README.md
├── requirements.txt
└── test_api.py
```

## Getting Started

### Prerequisites

- Python 3.10+
- PostgreSQL (for local execution)
- Docker Desktop and Docker Compose (for containerized execution)

### 1. Clone the repository

```bash
git clone https://github.com/KVC7121/Task_Manager.git
cd Task_Manager
```

### 2. Configure environment variables

Create a `.env` file in the project root.

```env
# Application database
DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/task_management

# Test database
TEST_DATABASE_URL=postgresql://USERNAME:PASSWORD@localhost:5432/task_management_test

# JWT configuration
JWT_SECRET_KEY=YOUR_SECRET_KEY
JWT_ALGORITHM=HS256

# Docker PostgreSQL configuration
POSTGRES_DB=task_management
POSTGRES_USER=postgres
POSTGRES_PASSWORD=YOUR_DATABASE_PASSWORD
```

**Important:**

- Create both PostgreSQL databases before running the application or tests.
- Use a separate database for testing. Never point `TEST_DATABASE_URL` to your production or main application database.
- The test configuration automatically creates and drops database tables during the test session.
- Keep `.env` out of version control. Never commit database credentials or JWT secrets.

### 3. Set up the Python environment

Create a virtual environment:

```bash
python -m venv venv
```

Activate the environment:

**Windows:**

```bash
venv\Scripts\activate
```

**Linux/macOS:**

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 4. Run database migrations

Ensure PostgreSQL is running and the configured application database exists.

```bash
alembic upgrade head
```

### 5. Start the application

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

### 6. Explore API documentation

FastAPI automatically generates interactive API documentation.

- **Swagger UI:** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

## Running with Docker

Docker Compose runs the API and PostgreSQL database together.

### 1. Build and start the containers

```bash
docker compose up --build -d
```

### 2. Run database migrations

```bash
docker compose exec api alembic upgrade head
```

### 3. Check container status

```bash
docker compose ps
```

### 4. Access the API

Swagger UI:

http://127.0.0.1:8000/docs

### 5. Stop the containers

```bash
docker compose down
```

PostgreSQL data is stored in a named Docker volume (`postgres_data`) and is preserved when containers are stopped or removed.

To remove the containers and the persisted database volume:

```bash
docker compose down -v
```

**Warning:** The `-v` option deletes the persisted PostgreSQL data.

## API Endpoints

### Authentication

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/auth/register` | Register a new user | No |
| POST | `/auth/login` | Authenticate and obtain JWT | No |
| GET | `/auth/me` | Retrieve current user profile | Yes |

### Task Management

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| POST | `/tasks` | Create a task | Yes |
| GET | `/tasks` | Retrieve tasks | Yes |
| GET | `/tasks/{task_id}` | Retrieve a specific task | Yes |
| PUT | `/tasks/{task_id}` | Fully update a task | Yes |
| PATCH | `/tasks/{task_id}` | Partially update a task | Yes |
| DELETE | `/tasks/{task_id}` | Delete a task | Yes |

### Task Search Demo

| Method | Endpoint | Description | Authentication |
|---|---|---|---|
| GET | `/tasks/search?keyword=...` | Search sample in-memory tasks | No |

**Note:** This is a demonstration endpoint that searches a predefined in-memory sample list. It does not query the PostgreSQL database.

### Filtering, Sorting and Pagination

The task listing endpoint supports filtering, sorting and pagination through query parameters.

**Example:**

```http
GET /tasks?status=pending&priority=high&sort_by=due_date&order=asc&skip=0&limit=10
```

Supported filters:

- `status`: Filter by task status.
- `priority`: Filter by task priority.

Supported sorting fields:

- `id`
- `title`
- `priority`
- `status`
- `due_date`

Pagination parameters:

- `skip`: Number of records to skip.
- `limit`: Maximum number of records to return (up to 100).

## Data Model

The application uses two primary database entities:

- **User:** Stores user account information, including username, email and hashed password.
- **Task:** Stores task information and associates each task with its owning user through a foreign key.

Each user can own multiple tasks. Task ownership is enforced at the API level, ensuring users can access and modify only their own records.

## Running Tests

### 1. Create the test database

Create a separate PostgreSQL database named `task_management_test` (or use the database name configured in `TEST_DATABASE_URL`).

Ensure the database credentials in `.env` allow the test suite to connect to it.

### 2. Run the automated test suite

Activate the project's virtual environment and execute:

```bash
python -m pytest -v
```

The test configuration automatically creates the required tables before the test session and removes them after the session completes.

**Important:** The test configuration creates and drops tables in the database specified by `TEST_DATABASE_URL`. Always use a dedicated test database. Never configure it to point to your application or production database.

### Test Coverage

The automated test suite covers:

- Basic API functionality.
- User registration and authentication.
- JWT validation.
- Task creation and retrieval.
- Task updates and deletion.
- User-specific task ownership.
- Request validation and error handling.

## Screenshots

### API Documentation
![Swagger UI Overview](screenshots/01_swagger_overview.png)

### Authentication
![JWT Authorization](screenshots/02_authorization.png)

### Task Management

**Task Creation**

![Task Creation](screenshots/03_task_creation.png)

**Successful Task Creation Response**

![Task Created Response](screenshots/04_task_created_response.png)

### Filtering and Pagination
![Filtering and Pagination](screenshots/05_filtering_and_pagination.png)

### Docker Deployment
![Docker Containers](screenshots/06_docker_containers.png)

## Future Improvements

Potential enhancements include:

- Refresh token implementation.
- Role-based access control.
- Additional automated test coverage.
- CI/CD integration.

## Author

**KVC7121**

GitHub: [github.com/KVC7121](https://github.com/KVC7121)

---

*Built as a hands-on backend development project focusing REST API design, authentication, relational database management, automated testing and containerization.*