# Status Page API

A REST API for a public status page, built with FastAPI and PostgreSQL. It stores
the services you want to watch, the health checks sent for them, incidents and
planned maintenance windows. Anyone can read the result from one endpoint:
`GET /status`.

## Features

- Service registry with criticality level (low, medium, high)
- Health check recording with response time and message
- Incident lifecycle with a state machine and update history
- Maintenance windows; checks inside a window are not counted in uptime
- Public status page: overall status, per-service status and uptime, active
  incidents, upcoming maintenance
- JWT authentication with user and admin roles
- Checker script that probes every service and sends the result every 5 minutes
- Interactive API documentation via Swagger UI

## Tech Stack

- Python 3.12
- FastAPI
- PostgreSQL
- SQLAlchemy 2.x + Alembic
- Pydantic (data validation)
- python-jose (JWT tokens), passlib + bcrypt (password hashing)
- httpx (checker script)
- pytest, ruff

## Setup

1. Clone the repository:

```powershell
git clone https://github.com/EndaLith/status-page-api.git
cd status-page-api
```

2. Create and activate a virtual environment:
```powershell
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:
```powershell
pip install -r requirements.txt
```

4. Copy the example env file and fill in real values:
```powershell
Copy-Item .env.example .env
```

5. Create the two databases (`statusdb` and `statuspage_test`), then create the tables:
```powershell
alembic upgrade head
```

6. Run the server:
```powershell
uvicorn app.main:app --reload
```

7. Open the interactive docs in your browser:
```text
http://127.0.0.1:8000/docs
```

## Run with Docker

Docker Compose starts the API and a PostgreSQL database together.

1. Open Docker Desktop.
2. Copy the example env file and fill in the values, including `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB`:
```powershell
Copy-Item .env.example .env
```
3. Build the image and start both containers:
```powershell
docker compose up --build
```
4. Open the interactive docs in your browser:
```text
http://127.0.0.1:8000/docs
```
5. Stop the containers with `Ctrl+C`, or run them in the background:
```powershell
docker compose up -d
docker compose ps
docker compose down
```

The API container runs `alembic upgrade head` before the server starts. Inside the container, the API connects to PostgreSQL at `db:5432`; the `DATABASE_URL` in `.env` points to `localhost` and is only for local use. Database data is stored in the `pgdata` volume. `docker compose down -v` removes the volume and all data. Tests run on the host, not in Docker.

## Run the tests

```powershell
python -m pytest -q
```

Tests use `TEST_DATABASE_URL` (database name must end with `statuspage_test`) and drop all tables between tests.

## Usage

1. Register via `POST /auth/register`. This always creates a regular `user`.
2. To get an admin, change `role` to `admin` for that user in the database.
3. Log in via `POST /auth/login` to receive a JWT access token.
4. Click "Authorize" in Swagger UI and enter your credentials.
5. Create services and incidents as admin.
6. Start `python checker.py` to fill the status page with real checks.
7. Read the result at `GET /status`.


## Endpoints

| Method | Endpoint                     | Description                              | Auth  |
|--------|------------------------------|------------------------------------------|-------|
| POST   | /auth/register               | Create a new user account                | No    |
| POST   | /auth/login                  | Log in and receive a token               | No    |
| GET    | /auth/me                     | Current user info                        | Yes   |
| GET    | /services                    | List active services                     | No    |
| GET    | /services/{id}               | Get one service                          | No    |
| POST   | /services                    | Create a service                         | Admin |
| PUT    | /services/{id}               | Update a service                         | Admin |
| DELETE | /services/{id}               | Archive a service                        | Admin |
| POST   | /services/{id}/health_checks | Record a health check                    | Admin |
| GET    | /services/{id}/health_checks | List health checks                       | No    |
| GET    | /services/{id}/uptime        | Uptime percent (`days`, default 30)      | No    |
| POST   | /incidents                   | Open an incident                         | Admin |
| GET    | /incidents                   | List incidents (`active=true` filter)    | No    |
| GET    | /incidents/{id}              | Incident detail with updates             | No    |
| PATCH  | /incidents/{id}/status       | Change status and add an update          | Admin |
| POST   | /maintenance-windows         | Create a maintenance window              | Admin |
| GET    | /maintenance-windows         | List windows (`upcoming=true` filter)    | No    |
| GET    | /status                      | Public status page                       | No    |

`GET /services/{id}/health_checks` accepts optional `since`, `until`, `limit`
(default 100) and `offset` query parameters.

`GET /status` needs no authentication. The other write endpoints need a JWT token
from `/auth/login` with the `admin` role.

## Status rules

- Order: maintenance first, then no check or a check older than 5 minutes means
  `unknown`, otherwise `operational` or `down`.
- Uptime covers the last 30 days by default. Checks inside a maintenance window
  are excluded.
- Overall status is the worst service status: `down` > `maintenance` > `unknown`
  > `operational`. No services means `unknown`.
- `GET /status` runs a fixed number of queries, no matter how many services or
  incidents exist. A test guards this.
- The checker marks a service as down only on 5xx responses. A 404 means the
  service answered, so it is up.

## Notes

- Incident status changes must follow the state machine in `app/incident_rules.py`.
- Run `ruff format .` and `ruff check --fix .` before each commit.