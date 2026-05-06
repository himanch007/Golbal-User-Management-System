# Global User Management System

FastAPI backend for user authentication, role-based access control, and multi-firm access management.

## Requirements

- Python 3.12+ recommended
- PostgreSQL running locally or via Docker

## Installation

1. Create and activate a virtual environment.

### Windows PowerShell

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies.

```powershell
pip install -r requirements.txt
```

## Environment Variables

Create a `.env` file in the project root.

### Required for local PostgreSQL

```env
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
POSTGRES_DB=Global_Authentication
SECRET_KEY=your-strong-secret-key
DOCS_URL=/docs
```

### Optional alternative

You can also provide a full SQLAlchemy database URL directly:

```env
DATABASE_URL=postgresql+psycopg://postgres:postgres@127.0.0.1:5432/Global_Authentication
SECRET_KEY=your-strong-secret-key
DOCS_URL=/docs
```

Notes:

- If `DATABASE_URL` is set, it takes precedence.
- Otherwise the app builds a PostgreSQL connection string from the `POSTGRES_*` variables.
- `SECRET_KEY` is used for JWT token signing.
- `DOCS_URL` controls the Swagger docs path.

To generate a strong secret key:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

## Running the App

Start the API with:

```powershell
.\venv\Scripts\python.exe -m uvicorn app:app --reload
```

Default local URLs:

- API: `http://127.0.0.1:8000`
- Swagger: `http://127.0.0.1:8000/docs`

## Database Migrations

Schema changes are managed with Alembic.

Run the current migrations:

```powershell
.\venv\Scripts\alembic.exe upgrade head
```

Create a new migration after model changes:

```powershell
.\venv\Scripts\alembic.exe revision --autogenerate -m "describe change"
```

Notes:

- Install Alembic in the environment before using these commands if it is not already available.
- Run migrations before starting the app against a fresh database.
- The application no longer creates tables automatically on startup.

## First-Time Setup

The project includes a one-time bootstrap flow to create the first platform user and first role. This bootstrap only works when there are no users and no roles in the database.

Suggested initial values:

```json
{
  "name": "Platform Owner",
  "email": "owner@example.com",
  "password": "StrongPassword123!",
  "reenteredPassword": "StrongPassword123!",
  "organization_id": "platform",
  "domain": "law_firm",
  "role_name": "Super Admin",
  "role_key": "super_admin",
  "permissions": []
}
```

After bootstrap, log in with the created user and continue setup from Swagger or your API client.

## Creating a New Firm

At the moment, a firm is represented by `organization_id`.

Typical setup flow:

1. Log in as the initial platform admin.
2. Create a firm-scoped `head_advocate` role for the new `organization_id`.
3. Create the first user for that firm.
4. Assign the firm role to that user.
5. Log in as that firm user and continue firm-level setup.

## Built-In Role Templates

When these role keys are created, default permissions are merged automatically:

- `super_admin`
- `head_advocate`
- `lawyer`
- `client`

These defaults are defined in [roles/utils/system_roles.py](roles/utils/system_roles.py).

## Project Structure

- `app.py` - FastAPI application entrypoint
- `core/` - settings, database, shared dependencies, authenticated route mounting
- `users/` - user models, controllers, validators, token/password utilities
- `roles/` - role models, controllers, validators, built-in permission templates
- `setup/` - first-time bootstrap flow
- `alembic/` - migration environment and revision files

## Notes

- Public registration currently creates users without roles.
- Role creation and role assignment are protected by permissions.
- Cross-firm isolation helpers exist, but full firm/resource isolation should be enforced in all future firm, case, and document endpoints.
- The app now uses PostgreSQL through SQLAlchemy ORM only; there are no raw SQL queries in the codebase.
