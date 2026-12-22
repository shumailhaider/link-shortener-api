# Link Shortener API

[![Tests](https://github.com/shumailhaider/link-shortener-api/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/shumailhaider/link-shortener-api/actions/workflows/test.yml)
[![Deploy](https://github.com/shumailhaider/link-shortener-api/actions/workflows/deploy.yml/badge.svg?branch=main)](https://github.com/shumailhaider/link-shortener-api/actions/workflows/deploy.yml)

Send it a long URL and it returns a short code.
Visiting the code redirects to the original URL and counts the click.
A stats endpoint shows how many clicks each link has had.

It is built with FastAPI and PostgreSQL, packaged with Docker, and deployed to AWS (EC2 and RDS) by GitHub Actions on every push to `main`.

## Run it locally

You need Docker with Compose. Nothing else to install or configure.

```bash
git clone https://github.com/shumailhaider/link-shortener-api.git
cd link-shortener-api
docker compose up
```

Then open http://localhost:8000/docs for the interactive API docs.

Compose starts Postgres, waits until it is healthy, runs the database migrations, then starts the app. Data is kept in a named volume, so it survives `docker compose down`. To wipe it, use `docker compose down -v`.

The database password in `docker-compose.yml` is a throwaway value for local use only.

## API

| Method | Endpoint | What it does | Success |
|---|---|---|---|
| `POST` | `/links` | Create a short link. Body: `{"url": "https://example.com"}` | `201` |
| `GET` | `/{code}` | Redirect to the original URL and count the click | `302` |
| `GET` | `/links/{code}/stats` | Get the link's clicks and creation date | `200` |
| `GET` | `/health` | Check that the app can reach the database | `200` |

Unknown codes return `404`, invalid URLs return `422`, and `/health` returns `503` if the database is unreachable.

```bash
curl -X POST http://localhost:8000/links \
     -H "Content-Type: application/json" \
     -d '{"url": "https://example.com"}'
# {"code": "aZ3kP9q", "original_url": "https://example.com/"}
```

## How it works

- **Unique codes:** each code is 7 random letters and digits. A unique index makes the database reject duplicates, and the API retries with a new code up to 5 times.
- **Accurate click counts:** clicks go up in a single SQL `UPDATE`, so two visits at the same moment can't overwrite each other.
- **Configuration:** settings come from environment variables, so no credentials live in the code.

```
├── main.py               API routes
├── models.py             SQLAlchemy model for the links table
├── schemas.py            Pydantic request and response models
├── db.py                 Database engine and session
├── config.py             Settings loaded from environment variables
├── utils.py              Short code generator
├── alembic/              Database migrations
├── tests/                pytest tests
├── scripts/              Smoke test used after each deploy
├── Dockerfile            Multi-stage image build
├── docker-compose.yml    Local setup: Postgres, migrations, app
└── .github/workflows/    Test and deploy pipelines
```

## How the pipeline works

**On every push and pull request**, `test.yml` starts a Postgres 16 container, runs the migrations against it, then runs pytest.

**On every push to `main`**, `deploy.yml` releases the new version:

1. **Test.** Runs the same tests. If they fail, nothing is deployed.
2. **Build and push.** Builds the Docker image, tags it with the commit SHA and pushes it to GitHub Container Registry.
3. **Open SSH.** Adds the runner's IP address to the EC2 security group, so port 22 is open to it only during the deploy.
4. **Migrate.** Pulls the new image on the server and runs the migrations against RDS.
5. **Replace the container.** Stops the old container and starts the new one.
6. **Smoke test.** Calls `/health` up to 10 times and fails the run if it never returns `200`. This catches an app that builds and passes its tests but crashes on the server.
7. **Close SSH.** Removes the runner's IP address again, even if an earlier step failed.

Pipeline credentials are stored in GitHub Secrets. The database URL is in a file on the server. Neither is in this repo.

## Run the tests

You need Python 3.9 and a PostgreSQL database.

> **Warning:** the tests delete every row in the `links` table. Use a separate test database.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

export APP_NAME=link-shortener-test
export DATABASE_URL=postgresql+psycopg://user:password@localhost:5432/linkshortener_test

alembic upgrade head
python -m pytest
```
