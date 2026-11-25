# SmartLogix

SmartLogix is a warehouse inventory web application for a small production company with a main warehouse and a packaging warehouse.

I am building this project to practise Python backend development using a workflow I know from logistics: receiving goods, moving them between warehouses, and issuing them for production.

## Current status

The project is at the initial setup stage. `main.py` creates the FastAPI application, and the folders for models, routers, services, database access, and tests are in place.

Inventory endpoints, database connectivity, authentication, the web interface, health checks, and tests are not implemented yet. The features below describe the planned MVP.

## The problem

When stock movements are recorded in spreadsheets or on paper, it can be difficult to see the current balance and understand how it changed.

SmartLogix will keep stock balances and movement history together. It will reject operations that would create negative stock. It tracks recorded quantities; physical stock still needs to be checked by warehouse staff.

## Planned MVP

- One organization and two fixed warehouses: `Main` and `Packaging`.
- 8–15 demo products with unique SKU codes.
- Whole-number quantities: stock can be zero, but movement quantities must be positive.
- Receive, issue, and transfer one product per operation.
- Stock balances, a low-stock indicator, and movement history with filters and pagination.
- Registration, login, logout, and two roles: `user` and `admin`.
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

Registration will always create a regular user. The first admin will be created separately, not through public registration. The public demo will contain shared, synthetic data only.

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
| Database | MariaDB, SQLAlchemy Core and PyMySQL |
| Schema changes | Alembic |
| Web interface | Jinja2, HTML/CSS |
| Authentication | Server-side sessions, password hashing, admin/user checks |
| Testing | pytest and HTTPX/TestClient |
| Code checks | Ruff |
| Deployment | Docker Compose, Caddy, Linux VM |
| CI | GitHub Actions |

Only the initial API and test dependencies are currently listed in `requirements.txt`. Other dependencies will be added when their features are implemented.

Docker, CI, and cloud deployment are planned parts of the MVP. Deployment will initially be manual after the checks pass. AWS Lightsail is the planned host, with Hetzner as an alternative.

## Current project structure

| Path | Purpose |
| --- | --- |
| `main.py` | FastAPI application |
| `models/` | Data models and validation |
| `routers/` | API routes; web routes will be added later |
| `services/` | Business operations |
| `database/` | Database access |
| `tests/` | Automated tests to be added |
| `docs/` | Public project documentation |
| `.env.example` | Planned database configuration |
| `requirements.txt` | Current dependencies |

The Python packages currently contain only empty `__init__.py` files. The structure will grow as functionality is added. Templates, static files, and migrations will be added at the relevant development step.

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

4. Start the application:

   ```bash
   python -m uvicorn main:app --reload
   ```

5. Open [Swagger UI](http://127.0.0.1:8000/docs).

There are no business endpoints yet. The root URL and `/health` do not have routes at this stage.

The values in `.env.example` are placeholders for the future database connection. The application does not load or use them yet. Real credentials must stay out of Git.

## Tests

The test folder is currently empty apart from `__init__.py`. Once tests are added, run them with:

```bash
python -m pytest
```

At this stage, pytest will have no tests to collect. Planned checks include validation, insufficient stock, transaction rollback, concurrent stock updates, duplicate requests, and access permissions.

## Development roadmap

- [x] Create the initial FastAPI application and package folders.
- [ ] Configure and verify the local development environment.
- [ ] Implement inventory rules and their first tests.
- [ ] Create the MariaDB schema, migrations, and demo data.
- [ ] Implement receive, issue, and atomic transfer operations.
- [ ] Add stock queries, movement history, and duplicate-request protection.
- [ ] Expose the operations through the REST API.
- [ ] Add registration, login/logout, and admin/user permissions.
- [ ] Build the web interface.
- [ ] Add CI checks and Docker Compose.
- [ ] Deploy the HTTPS demo and verify backup/restore.
- [ ] Add screenshots, setup instructions, and a short architecture overview.

## Working approach

I am developing the application step by step, using AI for explanations, planning, and code review. I aim to understand and be able to explain the code and technical decisions.

The project uses small functions, clear validation, and separate routes, services, and database access. New tools are added when they solve a specific problem.

## Author

Stoyan Mezinov
