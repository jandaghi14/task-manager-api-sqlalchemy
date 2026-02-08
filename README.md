# Task Manager API

A production-ready multi-user task management REST API built with FastAPI, featuring database relationships, token authentication, and comprehensive testing.

## Features

- 👥 **Multi-user support** with user registration
- 🔐 **Token-based authentication** for secure endpoints
- ✅ **Full CRUD operations** for tasks (Create, Read, Update, Delete)
- 🔗 **Database relationships** (One-to-Many: User → Tasks)
- 📧 **Background tasks** (simulated welcome emails)
- ✨ **Advanced validation** with Pydantic (cross-field validation)
- 🧪 **Comprehensive testing** - 9 tests with 100% pass rate
- 📊 **SQLAlchemy ORM** with SQLite database
- 🚀 **Auto-generated API documentation** at `/docs`

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **SQLAlchemy** - Python SQL toolkit and ORM
- **Pydantic** - Data validation with type hints
- **SQLite** - Lightweight database
- **pytest** - Testing framework with fixtures
- **Uvicorn** - ASGI server

## API Endpoints

### User Endpoints
- `POST /users` - Register a new user

### Task Endpoints (Authenticated)
- `POST /tasks` - Create a new task
- `GET /tasks` - Get all tasks for current user
- `PUT /tasks/{task_id}` - Update a task
- `DELETE /tasks/{task_id}` - Delete a task

## Installation

1. Clone the repository:
```bash
git clone https://github.com/jandaghi14/task-manager-api.git
cd task-manager-api
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

1. Start the server:
```bash
uvicorn main:app --reload
```

2. Access the API documentation:
```
http://127.0.0.1:8000/docs
```

3. Create a user:
```bash
curl -X POST "http://127.0.0.1:8000/users" \
  -H "Content-Type: application/json" \
  -d '{"username": "john", "email": "john@example.com", "password": "123456"}'
```

4. Create a task (with authentication):
```bash
curl -X POST "http://127.0.0.1:8000/tasks?user_id=1" \
  -H "Content-Type: application/json" \
  -H "token: secret-token" \
  -d '{"title": "Buy groceries", "priority": 3}'
```

## Authentication

All task endpoints require authentication via header:
```
token: secret-token
```

And query parameter:
```
?user_id=YOUR_USER_ID
```

## Testing

Run all tests:
```bash
pytest test_main.py -v
```

Expected output:
```
9 passed in X.XXs
```

## Project Structure
```
task-manager-api/
├── main.py              # FastAPI application and endpoints
├── models.py            # SQLAlchemy database models
├── schemas.py           # Pydantic schemas with validation
├── dependencies.py      # Authentication and dependencies
├── database.py          # Database configuration
├── test_main.py         # Comprehensive test suite
├── requirements.txt     # Python dependencies
└── README.md           # Project documentation
```

## Key Learning Outcomes

- Database relationships with SQLAlchemy (ForeignKey, relationship())
- FastAPI dependency injection patterns
- Pydantic validation (field validators, model validators)
- Background tasks for async operations
- Pytest fixtures and dependency overrides
- Token-based authentication
- RESTful API design principles

## Future Enhancements

- [ ] JWT authentication instead of simple tokens
- [ ] PostgreSQL support
- [ ] Alembic database migrations
- [ ] Task filtering and pagination
- [ ] User profile management
- [ ] Task categories and tags
- [ ] Due dates and reminders
- [ ] Deployment configuration

## Author

**Ali Jandaghi**
- GitHub: [@jandaghi14](https://github.com/jandaghi14)
- LinkedIn: [ali-jandaghi-9a3188b1](https://www.linkedin.com/in/ali-jandaghi-9a3188b1)

## License

This project is open source and available for educational purposes.

---

⭐ If you find this project helpful, please consider giving it a star!