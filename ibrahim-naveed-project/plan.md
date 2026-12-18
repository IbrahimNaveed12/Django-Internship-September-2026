# HireTrack — Job Portal & Applicant Tracking System (ATS)

## 1. Idea

HireTrack is a two-sided hiring platform and Applicant Tracking System (ATS) built with Django 5.2 LTS and Django REST Framework. It connects employers (Recruiters) and job seekers (Candidates) through a structured hiring workflow:

- **Recruiters** register a company profile, publish and manage job listings, review incoming applicants, store private evaluation notes, move candidates through a validated five-stage hiring pipeline (`Applied -> Shortlisted -> Interview -> Hired / Rejected`), schedule non-overlapping interviews, and export applicant rosters to CSV.
- **Candidates** build a profile with a live completeness meter, upload PDF resumes (stored safely in PostgreSQL `BinaryField` for ephemeral-disk deployment compatibility), search and filter open jobs, bookmark saved jobs, apply once per job, track real-time application status timelines, withdraw `Applied` applications, and confirm scheduled interviews.
- **Platform Admins** oversee the ecosystem via a customized Django Admin and a dedicated platform dashboard to verify companies and inspect platform metrics.

---

## 2. Features (Grouped by Role)

### Public
1. **Landing Page with Live Stats & Latest Jobs**: Hero job search bar, active open jobs and company counts, latest openings, and role-based onboarding CTAs.
2. **Multi-Criteria Job Search & Filters**: Keyword search across job title, company name, skills, and description (`Q` + `icontains`), plus filters for location, job type, work mode, experience level, minimum salary, posted timeframe, and sort order with query-preserving pagination.
3. **Public Company Directory & Company Profiles**: Browse registered companies, see verification badges, and view each company's currently open positions.

### Authentication & Accounts
4. **Role-Based Signup & Auth Flows**: Custom `User` model (`ADMIN`, `RECRUITER`, `CANDIDATE`) with self-signup restricted to Candidate or Recruiter, login, POST-only logout, account profile editing, password change, and full password reset flow.
5. **Role-Guarded Dashboards & 403 Enforcement**: Unified `/dashboard/` router redirecting each user to their role's dashboard, plus a `role_required` decorator returning a styled 403 page for unauthorized roles.

### Candidate Features
6. **Candidate Profile & Completeness Meter**: Editable profile (headline, summary, skills, experience years, education, LinkedIn/GitHub URLs) with a percentage completeness bar.
7. **PDF Resume Library**: Upload `.pdf` resumes (validated by extension, `%PDF-` magic bytes, and 2 MB cap), set a default current resume, download securely, and delete unattached resumes.
8. **Saved Jobs & One-Click Application**: Toggle saved jobs and apply to open jobs with a selected resume and cover letter, enforcing one application per job and blocking closed/expired listings.
9. **Application Status Timeline & Withdrawal**: View full audit history (`ApplicationStatusHistory`) per application and withdraw applications that are still in `APPLIED` status.
10. **Interview Confirmation**: View scheduled interview details (mode, link/location, time in `Asia/Karachi`, instructions) and confirm attendance.

### Recruiter Features
11. **Company Onboarding & Management**: Mandatory company creation flow before accessing job management, plus company profile editing.
12. **Job Lifecycle Management**: Create, edit, publish (`DRAFT -> OPEN`), close (`CLOSED`), reopen, preview, and conditionally delete jobs (blocked if applications exist).
13. **Applicant Filtering, Pipeline Board & Detail Workspace**: Filter applicants per job, manage candidates on a five-column server-rendered Kanban pipeline board with valid-only transition buttons, record private `recruiter_notes`, and view full audit trails.
14. **Non-Overlapping Interview Scheduler**: Schedule `ONLINE`, `ONSITE`, or `PHONE` interviews for `SHORTLISTED`/`INTERVIEW` applications with automatic transition to `INTERVIEW`, company-wide time-overlap prevention, and candidate email notifications.
15. **CSV Export & Recruiter Analytics Dashboard**: Export formula-safe CSV rosters per job (`applicants-<slug>.csv`) and view Chart.js visualizations (applications by status, 30-day trend) plus recent applicants and upcoming interviews.

### Admin Features
16. **Platform Dashboard & Company Verification**: Admin analytics dashboard (users by role, jobs by status, applications by status) with one-click company verify/unverify controls, plus customized Django Admin with inlines and bulk verification action.

### REST API
17. **JWT-Authenticated DRF API & OpenAPI Docs**: Full REST API with `djangorestframework-simplejwt` (`Bearer` tokens), object-level permissions, `django-filter` search/ordering, scoped throttling, and interactive Swagger UI + Redoc via `drf-spectacular`.

---

## 3. Data Models & Relationships

### Model Summary (9 Models Total)

| App | Model | Key Fields | Relationships & Constraints |
|---|---|---|---|
| `accounts` | `User` | `username`, `email` (unique), `role` (`ADMIN`/`RECRUITER`/`CANDIDATE`), `phone` | Extends `AbstractUser`; `is_superuser` forces `role=ADMIN` |
| `core` | `Company` | `name` (unique), `slug` (unique), `description`, `industry`, `size`, `location`, `website`, `logo_url`, `is_verified`, `created_at` | `owner` 1-1 `User` (`company`) |
| `core` | `JobPost` | `title`, `slug` (unique), `description`, `requirements`, `location`, `job_type`, `work_mode`, `experience_level`, `salary_min`, `salary_max`, `salary_currency`, `skills_required`, `deadline`, `status`, `published_at` | `company` FK `Company` (`jobs`); indexes on `(status, created_at)` & `deadline`; `salary_min <= salary_max` |
| `core` | `CandidateProfile` | `headline`, `summary`, `location`, `phone`, `skills`, `experience_years`, `education`, `linkedin_url`, `github_url`, `completeness` property | `user` 1-1 `User` (`candidate_profile`); `current_resume` FK `Resume` (`SET_NULL`) |
| `core` | `Resume` | `filename`, `data` (`BinaryField`), `size`, `uploaded_at` | `profile` FK `CandidateProfile` (`resumes`); PDF only, max 2 MB |
| `core` | `Application` | `cover_letter`, `status`, `recruiter_notes`, `applied_at`, `updated_at` | `job` FK `JobPost` (`PROTECT`); `candidate` FK `CandidateProfile` (`CASCADE`); `resume` FK `Resume` (`PROTECT`); `UniqueConstraint(job, candidate)`; index `(job, status)` |
| `core` | `ApplicationStatusHistory` | `from_status`, `to_status`, `note`, `changed_at` | `application` FK `Application` (`history`); `changed_by` FK `User` (`SET_NULL`); append-only |
| `core` | `InterviewSlot` | `starts_at`, `duration_minutes`, `mode`, `meeting_link`, `location`, `instructions`, `status`, `candidate_confirmed`, `created_at` | `application` FK `Application` (`interviews`); `scheduled_by` FK `User` (`SET_NULL`); no company-level overlap for `SCHEDULED` slots |
| `core` | `SavedJob` | `saved_at` | `candidate` FK `CandidateProfile`; `job` FK `JobPost`; `UniqueConstraint(candidate, job)` |

### Entity-Relationship Diagram

```mermaid
erDiagram
    User ||--o| Company : "owns (recruiter)"
    User ||--o| CandidateProfile : "has (candidate)"
    Company ||--o{ JobPost : "publishes"
    CandidateProfile ||--o{ Resume : "uploads"
    CandidateProfile ||--o{ Application : "submits"
    JobPost ||--o{ Application : "receives"
    Resume ||--o{ Application : "attached_to"
    Application ||--o{ ApplicationStatusHistory : "logs"
    Application ||--o{ InterviewSlot : "schedules"
    CandidateProfile ||--o{ SavedJob : "bookmarks"
    JobPost ||--o{ SavedJob : "saved_in"
    User ||--o{ ApplicationStatusHistory : "changed_by"
    User ||--o{ InterviewSlot : "scheduled_by"
```

---

## 4. Web Pages & URLs

### Public & Utility (`core`)
- `GET /` — Home page (hero search, live stats, latest jobs, how it works)
- `GET /jobs/` — Paginated job search & filters (page size 9)
- `GET /jobs/<slug>/` — Job detail (OPEN jobs publicly; DRAFT/CLOSED visible only to owning recruiter)
- `GET /companies/` — Public companies directory
- `GET /companies/<slug>/` — Company detail and open jobs
- `GET /healthz/` — Plain text `ok` health check
- Custom error handlers: `403.html`, `404.html`, `500.html`

### Accounts (`accounts` + root `/dashboard/`)
- `GET, POST /accounts/signup/` — Signup (Candidate or Recruiter)
- `GET, POST /accounts/login/` — Login
- `POST /accounts/logout/` — Logout (POST only)
- `GET, POST /accounts/profile/` — Account profile edit
- `GET, POST /accounts/password-change/` (+ done) — Password change
- `GET, POST /accounts/password-reset/` (+ done, confirm, complete) — Password reset
- `GET /dashboard/` — Role-aware redirect (`admin_dashboard` / `recruiter_dashboard` / `candidate_applications`)

### Candidate (`core`)
- `GET, POST /candidate/profile/` — Edit candidate profile + completeness bar
- `GET, POST /candidate/resumes/` — List and upload PDF resumes
- `POST /candidate/resumes/<id>/make-current/` — Set default resume
- `POST /candidate/resumes/<id>/delete/` — Delete unattached resume
- `GET, POST /jobs/<slug>/apply/` — Apply to an open job
- `POST /jobs/<slug>/save/` — Save/unsave job toggle
- `GET /candidate/saved-jobs/` — Saved jobs list
- `GET /candidate/applications/` — Candidate applications list (status filter)
- `GET /candidate/applications/<id>/` — Application detail, timeline, interviews
- `POST /candidate/applications/<id>/withdraw/` — Withdraw `APPLIED` application
- `POST /candidate/interviews/<id>/confirm/` — Confirm interview slot

### Recruiter (`core`)
- `GET /recruiter/dashboard/` — Stats, Chart.js charts, recent applicants, upcoming interviews
- `GET, POST /recruiter/company/create/` — Create company
- `GET, POST /recruiter/company/edit/` — Edit company
- `GET /recruiter/jobs/` — Manage own jobs (status filter, applicant counts)
- `GET, POST /recruiter/jobs/new/` — Create job
- `GET, POST /recruiter/jobs/<id>/edit/` — Edit job
- `POST /recruiter/jobs/<id>/delete/` — Delete job (only when 0 applications)
- `POST /recruiter/jobs/<id>/status/` — Publish / close / reopen job
- `GET /recruiter/jobs/<id>/applicants/` — Filterable applicants table
- `GET /recruiter/jobs/<id>/pipeline/` — 5-column pipeline board
- `GET /recruiter/jobs/<id>/applicants.csv` — CSV export
- `GET /recruiter/applications/<id>/` — Applicant detail, resume link, notes, timeline, actions
- `POST /recruiter/applications/<id>/status/` — Move status along `ALLOWED_TRANSITIONS`
- `POST /recruiter/applications/<id>/notes/` — Save private recruiter notes
- `GET, POST /recruiter/applications/<id>/interviews/new/` — Schedule interview
- `GET /recruiter/interviews/` — Upcoming & past interviews
- `POST /recruiter/interviews/<id>/cancel/` — Cancel scheduled interview
- `POST /recruiter/interviews/<id>/complete/` — Mark interview completed

### Resumes & Admin (`core`)
- `GET /resumes/<id>/download/` — Authorized PDF download (`inline`, `nosniff`)
- `GET, POST /dashboard/admin/` — Admin stats, charts, verify/unverify companies
- `ADMIN_URL` (default `/admin/`) — Customized Django Admin

---

## 5. REST API Endpoints (`/api/`)

All endpoints require `Authorization: Bearer <access>` except register, token, refresh, verify, schema, and docs.

- **Docs**: `GET /api/schema/`, `GET /api/docs/` (Swagger UI), `GET /api/redoc/`
- **Auth**: `POST /api/auth/register/`, `POST /api/auth/token/`, `POST /api/auth/token/refresh/`, `POST /api/auth/token/verify/`, `GET, PATCH /api/auth/me/`
- **Companies**: `GET, POST /api/companies/`, `GET, PUT, PATCH /api/companies/{id}/`
- **Jobs**: `GET, POST /api/jobs/`, `GET, PUT, PATCH, DELETE /api/jobs/{id}/`, `POST /api/jobs/{id}/set-status/`
- **Applications**: `GET, POST /api/applications/`, `GET, DELETE /api/applications/{id}/`, `POST /api/applications/{id}/change-status/`, `PATCH /api/applications/{id}/notes/`, `GET /api/applications/{id}/history/`
- **Interviews**: `GET, POST /api/interviews/`, `GET, PUT, PATCH, DELETE /api/interviews/{id}/`, `POST /api/interviews/{id}/confirm/`
- **Saved Jobs**: `GET, POST /api/saved-jobs/`, `DELETE /api/saved-jobs/{id}/`
- **Resumes**: `GET, POST /api/resumes/`, `DELETE /api/resumes/{id}/`, `GET /api/resumes/{id}/download/`
- **Profile**: `GET, PUT, PATCH /api/profile/`
- **Dashboard**: `GET /api/dashboard/stats/`

---

## 6. Tech Stack

- **Backend**: Python 3.12, Django 5.2 LTS
- **API & Auth**: Django REST Framework, `djangorestframework-simplejwt`, `drf-spectacular`, `django-filter`
- **Configuration & Database**: `python-decouple`, `dj-database-url`, `psycopg2-binary`, SQLite (local fallback), PostgreSQL (production)
- **Serving & Static**: Gunicorn (Linux/Render), WhiteNoise (`CompressedStaticFilesStorage`)
- **Frontend**: Bootstrap 5.3, Bootstrap Icons, Chart.js 4, Inter font, custom CSS & JS
- **Testing & Quality**: `pytest`, `pytest-django`, `pytest-cov`, `ruff` (dev check)

---

## 7. Security Plan

1. **Secrets & Config**: All sensitive settings (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`, `DATABASE_URL`) loaded via `python-decouple`. `.env` excluded in `.gitignore`; `.env.example` contains safe placeholders only. Production fails loudly if `SECRET_KEY` starts with `django-insecure` when `DEBUG=False`.
2. **Authentication & Authorization**: `role_required` decorator returns HTTP 403 for wrong roles; object-level views and API viewsets filter querysets by `request.user` / company ownership so cross-tenant access returns HTTP 404. `recruiter_notes` is excluded from candidate views and serializers.
3. **CSRF, XSS & State Safety**: All HTML forms include `{% csrf_token %}`; zero `@csrf_exempt`; zero `|safe` or `mark_safe` on user data; all mutations require `POST` (including logout); redirect URLs validated with `url_has_allowed_host_and_scheme`.
4. **File Upload Hardening**: Resumes validate `.pdf` extension, `%PDF-` magic bytes, non-empty 2 MB max size, slugified filename, storage in PostgreSQL `BinaryField`, and private download view with `X-Content-Type-Options: nosniff`.
5. **API Security**: JWT-only default authentication (so unauthenticated calls return 401), scoped `auth` throttling (`10/min`), user (`120/min`) and anon (`30/min`) rate limits.
6. **CSV & Production Hardening**: CSV export neutralizes leading `=`, `+`, `-`, `@` characters. Production settings enforce secure cookies, HSTS, `SECURE_PROXY_SSL_HEADER`, `X_FRAME_OPTIONS = 'DENY'`, and `SECURE_REFERRER_POLICY = 'same-origin'`.

---

## 8. Testing Plan

- **Framework**: `pytest` + `pytest-django` + `pytest-cov` configured in `pytest.ini` (`tests/test_*.py`).
- **Mandatory Grader Tests**:
  1. `test_job_str_returns_title_and_company`
  2. `test_duplicate_application_is_rejected`
  3. `test_home_page_loads`
  4. `test_candidate_cannot_open_recruiter_dashboard`
  5. `test_api_requires_token_returns_401`
- **Comprehensive Suite (45+ tests, target >= 85% coverage)**:
  - `test_models.py`: constraints, `clean()` validations, slug collision handling, properties, superuser role coercion.
  - `test_services.py`: PDF validation, `apply_to_job`, `ALLOWED_TRANSITIONS`, history logging, interview scheduling/overlap, recruiter/admin stats.
  - `test_views.py`: role flows, search/filters, pagination preservation, N+1 query budget assertion (`django_assert_max_num_queries`), CSV export + formula guard, resume upload/download auth, 403/404/healthz.
  - `test_api.py`: JWT auth, 401 checks, role/object permissions, pipeline transitions, 409 delete protection, Swagger schema/docs, multipart resume upload, `recruiter_notes` exclusion.

---

## 9. Deployment Plan (Render)

- **Target Host**: Render Web Service + Render PostgreSQL database.
- **Root Directory**: `ibrahim-naveed-project`
- **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate && python manage.py seed_demo_data`
- **Start Command**: `gunicorn config.wsgi:application`
- **Health Check**: `/healthz/`
- **Ephemeral Disk Strategy**: Resumes stored as binary data in PostgreSQL (`core.Resume.data`) so uploaded files persist across Render restarts and redeploys.
- **Verification**: Run `python manage.py check --deploy` with `DEBUG=False`, `SECURE_SSL_REDIRECT=True`, `SECURE_HSTS_SECONDS=3600`, and a strong non-`django-insecure` `SECRET_KEY` to confirm 0 issues.

---

## 10. Who Does What and When

| Phase | Owner | Deliverables | Schedule |
|---|---|---|---|
| Phase 0: Recon | Ibrahim + Pair-Programmer | Repo init/branch check, `docs/MASTER_PROMPT.md`, `PROGRESS.md` | Day 1 |
| Phase 1: Planning | Ibrahim + Pair-Programmer | `plan.md` committed prior to code | Day 1 |
| Phase 2: Scaffolding | Pair-Programmer | Virtualenv, pinned dependencies, `config`, apps, `.gitignore`, `.env.example`, `settings.py` | Day 2 |
| Phase 3: Accounts | Pair-Programmer | Custom `User`, auth views, POST logout, password reset, `role_required`, `/dashboard/` | Day 2–3 |
| Phase 4: Models & Admin | Pair-Programmer | 8 `core` models, migrations, customized Django Admin | Day 3 |
| Phase 5: Services Layer | Pair-Programmer | `core/services.py` (resume validation, apply, pipeline transitions, interviews, stats) | Day 4 |
| Phase 6–7: Web Views, UI & Resumes | Pair-Programmer | Bootstrap 5 templates, public/candidate/recruiter/admin views, pipeline board, CSV, PDF download | Day 5–6 |
| Phase 8: REST API | Pair-Programmer | DRF serializers, permissions, viewsets, JWT, filters, Swagger/Redoc | Day 7 |
| Phase 9: Demo Data | Pair-Programmer | Idempotent `seed_demo_data` command with `--reset` | Day 7 |
| Phase 10: Automated Tests | Pair-Programmer | 45+ `pytest` tests across models, services, views, API; >= 85% coverage | Day 8 |
| Phase 11–12: Polish & Hardening | Pair-Programmer | Responsive checks (360/768/1440px), `ruff`, `check --deploy`, secret scan | Day 9 |
| Phase 13–15: Docs, Screenshots & Audit | Ibrahim + Pair-Programmer | `README.md`, `docs/viva-notes.md`, 18 screenshots, final audit | Day 9–10 |
| Deployment & Final PR | Ibrahim | Push to GitHub fork, Render deploy, live URL update, PR to Jamwah repo | Day 10 |
