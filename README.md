# SmartLogix

SmartLogix is a warehouse inventory web application for a small production company with a main warehouse and a packaging warehouse.

I am building this project to practise Python backend development using a workflow I know from logistics: receiving goods, moving them between warehouses, and issuing them for production.

## Current status

- The public [product catalogue](http://127.0.0.1:8000/products) lists active products by SKU.
- The Web and API support registration, login, and logout. Admins and owners can search for regular users and activate or deactivate their accounts.
- MariaDB stores the project data and server-side sessions. The schema and demo seed are available under `database/`.

Product details and editing, stock balances on the dashboard, movement operations, and health checks are planned.

## The problem

When stock movements are recorded in spreadsheets or on paper, it can be difficult to see the current balance and understand how it changed.

SmartLogix will keep stock balances and movement history together. It will reject operations that would create negative stock. It tracks recorded quantities; physical stock still needs to be checked by warehouse staff.

## Planned MVP

- One organization and two fixed warehouses: `Main` and `Packaging`.
- 8–15 demo products with unique SKU codes.
- Whole-number quantities: stock can be zero, but movement quantities must be positive.
- Receive, issue, and transfer one product per operation.
- Stock balances, a low-stock indicator, and movement history with filters and pagination.
- Registration, login, logout, and three roles: `user`, `admin`, and `owner`.
- A simple web interface using Jinja2 and HTML/CSS.
- A REST API using the same business logic as the web interface.
- Tests, Docker Compose, GitHub Actions checks, and a public HTTPS demo.

Orders, reservations, batches, forecasting, and AI features are outside the first release. HTMX is optional.

### User roles

| Action | User | Admin |
| --- | --- | --- |
| View stock and movement history | Yes | Yes |
| Receive, issue, and transfer stock | Yes | Yes |
| Add products and edit names, descriptions, and low-stock thresholds | No | Yes |
| Activate or deactivate regular users | No | Yes |
| Directly edit stock balances or delete movements | No | No |

Registration creates a regular user. The owner can also manage regular user accounts. Privileged accounts are set up separately. The public demo will contain shared, synthetic data only.

### Core business rules

1. A movement quantity must be a positive integer.
2. An issue or transfer cannot reduce stock below zero.
3. The source and destination of a transfer must be different.
4. Balance updates and the movement record must be saved in one database transaction.
5. A rejected operation must leave balances and movement history unchanged.
6. Retrying the same operation with the same request key must not create a second movement.
7. Permissions must be checked on the server, not only by hiding buttons.

## Example workflow

| Step | Operation | Main | Packaging | Result |
| --- | --- | ---: | ---: | --- |
| Start | Initial stock | 12 | 3 | — |
| 1 | Receive 8 in Main | 20 | 3 | Accepted |
| 2 | Transfer 5 from Main to Packaging | 15 | 8 | Accepted |
| 3 | Issue 6 from Packaging | 15 | 2 | Accepted |
| 4 | Attempt to issue 4 from Packaging | 15 | 2 | Rejected |

Final balances: **Main = 15, Packaging = 2, total = 17**.

The scenario adds three successful movements. The rejected operation adds none. Initial quantities will be recorded as opening receipts when the demo data is created.

## Technology plan

| Area | Technology |
| --- | --- |
| Backend | Python, FastAPI, Pydantic |
| Database | MariaDB with direct, parameterized SQL through the `mariadb` Python driver |
| Database setup | SQL schema and demo seed scripts |
| Web interface | Jinja2, HTML/CSS |
| Authentication | Server-side sessions, Argon2 password hashing, role checks, and CSRF protection for Web forms |
| Testing | pytest and HTTPX/TestClient |
| Code checks | Ruff |
| Deployment | Docker Compose, Caddy, Linux VM |
| CI | GitHub Actions |

Docker, CI, and cloud deployment are planned parts of the MVP. Deployment will initially be manual after the checks pass. AWS Lightsail is the planned host, with Hetzner as an alternative.

## Current project structure

| Path | Purpose |
| --- | --- |
| `main.py` | FastAPI application |
| `models/` | Data models and validation |
| `routers/` | API and Web routes |
| `services/` | Business operations |
| `database/` | Database access |
| `tests/` | Auth validation and product catalogue checks |
| `docs/` | Public project documentation |
| `.env.example` | Database and session settings |
| `requirements.txt` | Current dependencies |

## Run locally

Run these commands from the project root, where `main.py` and `requirements.txt` are located.

1. Create a virtual environment:

   ```bash
   python -m venv .venv
   ```

2. Activate it in Windows PowerShell:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   On macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install the current dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start MariaDB. On a fresh local instance, run `database/schema.sql` and then `database/seed.sql` with an account that can create the database and tables. For example, from the project root in the MariaDB client:

   ```sql
   SOURCE database/schema.sql
   SOURCE database/seed.sql
   ```

   The seed adds the role rows used by registration and demo data. To work with a blank catalogue and still register users, install the role rows from the seed. An existing database needs the current schema, including `user_sessions`.

5. Copy `.env.example` to `.env`. Set `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, and `DB_PASSWORD` for your MariaDB instance. Use an account with read and write access to the project tables. Set `SESSION_SECRET` to a private random value. For local HTTP, set `COOKIE_SECURE=false`. Use `COOKIE_SECURE=true` over HTTPS.

6. Start the application:

   ```bash
   python -m uvicorn main:app --reload
   ```

7. Open the [home page](http://127.0.0.1:8000/), [catalogue](http://127.0.0.1:8000/products), or [Swagger UI](http://127.0.0.1:8000/docs).

## Tests

Run the tests from the project root:

```bash
python -m pytest
```

The tests cover auth request validation and OpenAPI models, product row mapping, and HTML rendering. Database calls are mocked.

## Development roadmap

- [x] Create the initial FastAPI application and package folders.
- [ ] Configure and verify the local development environment.
- [ ] Implement inventory rules and their first tests.
- [ ] Create the MariaDB schema, migrations, and demo data.
- [ ] Implement receive, issue, and atomic transfer operations.
- [ ] Add stock queries, movement history, and duplicate-request protection.
- [ ] Expose the operations through the REST API.
- [x] Add registration, login/logout, and user management permissions.
- [ ] Build the web interface.
- [ ] Add CI checks and Docker Compose.
- [ ] Deploy the HTTPS demo and verify backup/restore.
- [ ] Add screenshots, setup instructions, and a short architecture overview.

## Working approach

I am developing the application step by step, using AI for explanations, planning, and code review. I aim to understand and be able to explain the code and technical decisions.

The project uses small functions, clear validation, and separate routes, services, and database access. New tools are added when they solve a specific problem.

## Author

Stoyan Mezinov
