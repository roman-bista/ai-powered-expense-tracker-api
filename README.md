# ai-powered-expense-tracker-api


# AI-Powered Expense Tracker API

An AI-powered personal finance management API built with FastAPI and PostgreSQL. The project aims to help users manage transactions, understand spending patterns, and receive intelligent financial insights.

**Status:** 🚧 Under Development

## Features

### Core Backend
- User registration and authentication
- JWT-based authentication
- Income and expense management
- Transaction categorization
- User-specific financial records
- Financial summaries and analytics

### AI Features (Planned)
- AI-powered spending analysis
- Personalized financial insights
- Unusual spending detection
- Natural-language financial queries
- Intelligent budget recommendations

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Programming language |
| FastAPI | REST API framework |
| Uvicorn | ASGI server |
| PostgreSQL | Database |
| SQLAlchemy | ORM |
| Alembic | Database migrations |
| Pydantic | Data validation |
| Pytest | Testing |
| Docker | Containerization |
| LLM API | AI integration |

## Project Architecture

The application will follow a modular monolith architecture with separate API, service, repository, schema, and model layers.

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/roman-bista/ai-powered-expense-tracker-api.git
cd ai-powered-expense-tracker-api
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Run the development server

```bash
uv run uvicorn app.main:app --reload
```

## API Documentation

Once the application is running:

- Swagger UI: `/docs`
- ReDoc: `/redoc`

## Development Roadmap

- [x] GitHub repository initialization
- [x] Python environment setup
- [x] FastAPI and Uvicorn installation
- [ ] Application structure
- [ ] Database integration
- [ ] Authentication
- [ ] Transaction management
- [ ] Financial analytics
- [ ] AI integration
- [ ] Automated testing
- [ ] Docker setup
- [ ] Deployment

## Author

**Roman Bista**

GitHub: https://github.com/roman-bista

---

This project is being developed as a practical backend and AI engineering portfolio project.
