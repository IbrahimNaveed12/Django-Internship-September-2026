# HireTrack Job Portal & Applicant Tracking System

An end-to-end Django job portal and applicant tracking system for candidates, recruiters, and platform administrators.

[![Python](https://img.shields.io/badge/Python-3.12-blue)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-5.2-green)](https://www.djangoproject.com/)
[![DRF](https://img.shields.io/badge/API-Django%20REST%20Framework-red)](https://www.django-rest-framework.org/)

## Live demo

- **Application:** https://YOUR-APP-NAME.onrender.com (replace after deployment)
- **API documentation:** https://YOUR-APP-NAME.onrender.com/api/docs/
- **Demo candidate:** `demo_candidate` / `Demo@12345`
- **Demo recruiter:** `demo_recruiter` / `Demo@12345`
- Demo accounts are for demonstration only. The seed command does not create a platform admin unless deployment environment credentials are provided.

## Screenshots

| View | Preview | View | Preview |
| --- | --- | --- | --- |
| Home page (desktop) | ![Home page](screenshots/01-home.png) | Job search with filters | ![Job search](screenshots/02-job-search.png) |
| Job detail page | ![Job detail](screenshots/03-job-detail.png) | Account signup | ![Signup](screenshots/04-signup.png) |
| Candidate applications | ![Candidate applications](screenshots/05-candidate-dashboard-applications.png) | Application status timeline | ![Application timeline](screenshots/06-application-timeline.png) |
| PDF resume upload & library | ![Resume upload](screenshots/07-resume-upload.png) | Recruiter dashboard & charts | ![Recruiter dashboard](screenshots/08-recruiter-dashboard.png) |
| Post a job form | ![Job form](screenshots/09-job-form.png) | Five-stage hiring pipeline board | ![Pipeline board](screenshots/10-pipeline-board.png) |
| Applicant review workspace | ![Applicant detail](screenshots/11-applicant-detail.png) | Interview scheduler form | ![Interview scheduler](screenshots/12-interview-scheduler.png) |
| Platform admin dashboard | ![Admin dashboard](screenshots/13-admin-dashboard.png) | Swagger UI API documentation | ![Swagger docs](screenshots/14-swagger-docs.png) |
| Mobile home (`390x844`) | ![Mobile home](screenshots/16-mobile-home.png) | Mobile job search (`390x844`) | ![Mobile job search](screenshots/17-mobile-job-search.png) |
| Mobile pipeline board (`390x844`) | ![Mobile pipeline](screenshots/18-mobile-pipeline.png) | | |

<!-- Uncomment after capturing `screenshots/15-pytest-passing.png` in PowerShell:
| Pytest suite passing | ![Pytest passing](screenshots/15-pytest-passing.png) |
-->

## Features

### Candidates

- Search and filter public jobs; save jobs and apply once per job.
- Maintain a career profile and private PDF resume library.
- Review application status history and confirm interview attendance.

### Recruiters

- Manage a company profile and job postings.
- Review applicants, move applications through the pipeline, export CSV, and schedule interviews.
- View recruiter dashboard statistics and upcoming interviews.

### Platform administrators

- Review platform statistics and verify companies through the custom dashboard or Django admin.

### API

- JWT authentication, role and object permissions, filters, pagination, throttling, OpenAPI schema, Swagger UI, and Redoc.

## Tech stack

- Python 3.12.10, Django 5.2.20, Django REST Framework, SimpleJWT, drf-spectacular
- SQLite for local development; PostgreSQL through `DATABASE_URL` in production
- Bootstrap 5, Bootstrap Icons, WhiteNoise, pytest, pytest-django, pytest-cov, Ruff

## Architecture

```text
accounts/       Custom user, account forms, authentication, profile and role checks
api/            DRF serializers, filters, permissions, viewsets and API routes
config/         Django settings, root URLs and WSGI entry point
core/           Domain models, business services, web views and seed command
templates/      Shared layout, account and role-based pages
static/         CSS, JavaScript, favicon and hero illustration
tests/          Model, service, view, API and seed-command tests
docs/           Master specification and viva notes
```

The services layer in `core/services.py` centralizes resume validation, application creation, allowed status transitions, interview scheduling, and statistics. Web views and API actions use these rules so state changes are checked on the server.

```mermaid
erDiagram
    USER ||--o| CANDIDATE_PROFILE : has
    USER ||--o| COMPANY : recruits_for
    COMPANY ||--o{ JOB_POST : publishes
    USER ||--o{ RESUME : owns
    USER ||--o{ APPLICATION : submits
    JOB_POST ||--o{ APPLICATION : receives
    RESUME ||--o{ APPLICATION : attached_to
    APPLICATION ||--o{ APPLICATION_STATUS_HISTORY : records
    APPLICATION ||--o{ INTERVIEW_SLOT : schedules
    USER ||--o{ SAVED_JOB : saves
    JOB_POST ||--o{ SAVED_JOB : bookmarked
```

### Application pipeline

```mermaid
stateDiagram-v2
    [*] --> APPLIED
    APPLIED --> SHORTLISTED
    APPLIED --> REJECTED
    SHORTLISTED --> INTERVIEW
    SHORTLISTED --> REJECTED
    INTERVIEW --> HIRED
    INTERVIEW --> REJECTED
```

The allowed transition map in `core/services.py` is authoritative. Each transition records an `ApplicationStatusHistory` row; terminal states cannot be reopened through the pipeline.

## API overview

All endpoints are rooted at `/api/`.

| Endpoint | Purpose |
| --- | --- |
| `POST /auth/token/` | Obtain JWT access and refresh tokens |
| `POST /auth/token/refresh/` | Refresh access token |
| `GET /auth/me/` | Current authenticated user |
| `GET /jobs/` | Searchable, filterable paginated jobs |
| `GET /companies/` | Company listing |
| `/applications/` | Candidate applications and recruiter pipeline actions |
| `/interviews/` | Interview slots and confirmation actions |
| `/saved-jobs/` | Candidate saved jobs |
| `/resumes/` | Candidate resume metadata and upload/download actions |
| `GET /schema/` | OpenAPI schema |
| `GET /docs/`, `/redoc/` | Swagger UI and Redoc |

Get a token with a demo username and password:

```bash
curl -X POST https://YOUR-APP-NAME.onrender.com/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"demo_candidate","password":"Demo@12345"}'
```

Use the returned `access` token on protected requests:

```bash
curl https://YOUR-APP-NAME.onrender.com/api/jobs/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

In Swagger, open **Authorize**, enter `Bearer YOUR_ACCESS_TOKEN`, then authorize. Never put a real token in this repository.

## Local setup

From the repository root (`ibrahim-naveed-project`):

### Windows PowerShell

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

### macOS / Linux

```bash
python3.12 -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py seed_demo_data
python manage.py runserver
```

Edit `.env` and replace the sample `SECRET_KEY` before using the app outside local development. Run the full test suite and coverage report with:

```bash
pytest -q
pytest --cov=accounts --cov=core --cov=api --cov-report=term-missing
ruff check .
```

On Windows, if `runserver` fails with `PermissionError: [WinError 5]` while Django reads `HKCU\Console` to configure colors, retry from PowerShell with temporary no-color environment variables:

```powershell
$env:WT_SESSION = 'codex'
$env:DJANGO_COLORS = 'nocolor'
python manage.py runserver
```

After stopping the server, clear the temporary values with `Remove-Item Env:\WT_SESSION,Env:\DJANGO_COLORS`.

## Environment variables

| Name | Required | Example | Purpose |
| --- | --- | --- | --- |
| `SECRET_KEY` | Yes | Generate a new Django key | Django signing and cryptographic functions |
| `DEBUG` | No | `True` locally, `False` in production | Enables development diagnostics |
| `ALLOWED_HOSTS` | Production | `your-app.onrender.com` | Host header allowlist |
| `CSRF_TRUSTED_ORIGINS` | Production | `https://your-app.onrender.com` | Trusted HTTPS form origins |
| `DATABASE_URL` | No | `sqlite:///db.sqlite3` | Database connection; use Render’s internal PostgreSQL URL in production |
| `SECURE_SSL_REDIRECT` | Production | `True` | Redirect HTTP requests to HTTPS |
| `SECURE_HSTS_SECONDS` | Production | `3600` for the project check | HSTS max-age in seconds |
| `SECURE_HSTS_PRELOAD` | Optional | `False` locally | Enable the HSTS preload directive only when using at least 31536000 seconds and HTTPS everywhere |
| `PYTHON_VERSION` | Render | `3.12.10` | Match the local Python version |
| `DJANGO_SUPERUSER_USERNAME` | Optional | Set privately | Optional admin account created by the seed command |
| `DJANGO_SUPERUSER_EMAIL` | Optional | Set privately | Optional admin account email |
| `DJANGO_SUPERUSER_PASSWORD` | Optional | Set privately | Optional admin password; never commit it |

## Testing

The suite covers account and role behavior, model constraints, business services, web flows, API permissions/actions, and seed idempotency/reset. The last recorded run passed **112 tests** with **86% overall coverage** across `accounts`, `core`, and `api`. See `PROGRESS.md` for gate output and caveats.

## Deployment on Render

1. Deploy from MY FORK (`IbrahimNaveed12/Django-Internship-September-2026`, branch `project/ibrahim-naveed`), because Render cannot access the Jamwah repo. Set **Root Directory** to `ibrahim-naveed-project`.
2. Create a PostgreSQL database first, then a Web Service. Use the database's **Internal Database URL** as `DATABASE_URL`.
3. **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_demo_data`
4. **Start Command:** `gunicorn config.wsgi:application`
5. Set `SECRET_KEY` (generate with `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`), `DEBUG=False`, `ALLOWED_HOSTS=<your-app>.onrender.com`, `CSRF_TRUSTED_ORIGINS=https://<your-app>.onrender.com`, `DATABASE_URL`, `SECURE_SSL_REDIRECT=True`, and `PYTHON_VERSION=3.12.10`. Optionally set `DJANGO_SUPERUSER_USERNAME/EMAIL/PASSWORD` privately for the admin account created by the seed command.
6. **Health Check Path:** `/healthz/`.

Free web services sleep after inactivity, so the first request can be slow. Free Render PostgreSQL databases expire after a limited period; check Render's current documentation and the database expiry before the grading date. Verify these instructions against the current Render documentation before deployment. For HSTS browser preload eligibility, use `SECURE_HSTS_PRELOAD=True`, a max-age of at least one year, and HTTPS throughout the site.

## Preparing a pull request

The project branch is `project/ibrahim-naveed`. After reviewing the changes and completing the manual screenshot checklist, push this branch to your fork and open a pull request from that fork to `JAMWAHSTUDIOS/Django-Internship-September-2026`. Example commands (run only when you are ready to publish):

```bash
git remote add origin https://github.com/IbrahimNaveed12/Django-Internship-September-2026.git
git push -u origin project/ibrahim-naveed
```

Do not open the pull request until the screenshot inventory and final checklist in `PROGRESS.md` are complete.

## Security and design decisions

- `.env` holds local secrets and is ignored by Git; `.env.example` contains only placeholders.
- The custom `accounts.User` model supports candidate, recruiter, and administrator roles.
- Resume bytes are stored in PostgreSQL `BinaryField` records rather than an ephemeral upload directory; authorized downloads use a private view.
- `core/services.py` is the shared business-rule boundary for web and API operations.
- Role checks and object-scoped querysets prevent users from accessing another company’s applications or another candidate’s resumes.
- Status-changing actions use POST; forms use CSRF protection. API authentication uses JWT.

## Design decisions

The custom user model was created before the first migration to keep role-based identity consistent. The services layer avoids duplicating validation across web and REST endpoints. Resume bytes live in the database because Render's free web service has ephemeral disk storage. API serializers expose resume metadata, not the file bytes.

## Author

[Muhammad Ibrahim Naveed](https://github.com/IbrahimNaveed12) · [LinkedIn](https://www.linkedin.com/in/muhammad-ibrahim-naveed/) · [ibrahimnaveed00@gmail.com](mailto:ibrahimnaveed00@gmail.com)
