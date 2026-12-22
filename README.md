# Link Shortener API

[![Tests](https://github.com/shumailhaider/link-shortener-api/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/shumailhaider/link-shortener-api/actions/workflows/test.yml)
[![Deploy](https://github.com/shumailhaider/link-shortener-api/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/shumailhaider/link-shortener-api/actions/workflows/deploy.yml)

A URL shortener backend built with **FastAPI** and **PostgreSQL**. Send it a long URL and it returns a short code. Visiting the code redirects to the original URL and counts the click.

> 🚧 **Work in progress.** The core API below works and is tested. More features are being added. See the [roadmap](#roadmap).

## Features

- **Short codes** made of 7 random letters and digits, generated with Python's `secrets` module
- **Collision-safe:** a unique index on the code column means a duplicate code is rejected by the database. The API rolls back and retries with a new code, up to 5 times.
- **Redirects with click counting:** clicks are incremented in a single SQL `UPDATE` (`clicks = clicks + 1`), so two visits at the same moment can't overwrite each other's count
- **Stats endpoint** showing clicks and creation date for any link
- **URL validation** with Pydantic: invalid URLs are rejected with a `422` error before they reach the database
- **Health check** that actually queries the database and returns `503` if it's unreachable
- **Database migrations** with Alembic
- **Configuration from environment variables** (`pydantic-settings`), so no secrets live in the code
- **Structured logging** to stdout
- **Automated tests** with pytest

## API

| Method | Endpoint | What it does | Success |
|---|---|---|---|
| `POST` | `/links` | Create a short link. Body: `{"url": "https://example.com"}` | `201` |
| `GET` | `/{code}` | Redirect to the original URL and count the click | `302` |
| `GET` | `/links/{code}/stats` | Get the link's clicks and creation date | `200` |
| `GET` | `/health` | Check the app and database are up | `200` / `503` |

Unknown codes return `404`. FastAPI also generates interactive docs at `/docs` while the app is running.

**Example**

```bash
curl -X POST http://localhost:8000/links \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com"}'
# {"code": "aZ3kP9q", "original_url": "https://example.com/"}
```

## Built with

Python · FastAPI · PostgreSQL · SQLAlchemy 2.0 · Alembic · Pydantic · pytest · Uvicorn

## Project structure

```
├── main.py          API routes
├── models.py        SQLAlchemy model for the links table
├── schemas.py       Pydantic request and response models
├── db.py            Database engine and session
├── config.py        Settings loaded from environment variables
├── utils.py         Short code generator
├── alembic/         Database migrations
└── tests/           pytest tests
```

## Run it locally

You need Python 3.9+ and PostgreSQL.

1. Create a virtual environment and install the dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-dev.txt
   ```
2. Create a PostgreSQL database, then copy `.env.example` to `.env` and fill it in:
   ```
   APP_NAME=Link Shortener
   LOG_LEVEL=INFO
   DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/link_shortener
   ```
3. Create the tables:
   ```bash
   alembic upgrade head
   ```
4. Start the server:
   ```bash
   uvicorn main:app --reload
   ```
   Then open http://localhost:8000/docs.

## Tests

```bash
pytest
```

The tests clear the `links` table before each run, so point `DATABASE_URL` at a separate test database.

## Roadmap

This project is being built in stages, from a local API to a containerised app deployed on AWS with automatic deployments.

- [x] **Stage 1: The app.** FastAPI + PostgreSQL, Alembic migrations, config from environment variables, health check, stdout logging, pytest tests
- [ ] **Stage 2: Docker.** Dockerfile (multi-stage, under 200 MB), docker-compose running the app and Postgres together with a persistent volume, image published to GitHub Container Registry
- [ ] **Stage 3: AWS.** Run the container on EC2 with an RDS PostgreSQL database, nginx as a reverse proxy, an S3 feature (CSV import/export of links) using an IAM role instead of hardcoded keys
- [ ] **Stage 4: CI/CD.** GitHub Actions to run the tests against a Postgres service container on every push, then build, publish and deploy to EC2 automatically on merge to `main`, with a post-deploy health check
