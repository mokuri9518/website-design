# Grand Horizon Hotel - Deployment Lab

This Flask and PostgreSQL app is prepared for the deployment steps covered on 2026-12-23.

## Step 1: Make the app deployable

The project is in `12-23/` and includes:

- `app.py`
- `requirements.txt`
- `templates/`
- `static/`
- `.env.example`
- `.gitignore`
- `schema.sql`
- `hotel.sql`

## Step 2: Test locally

1. Create a virtual environment and install dependencies:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env`, replace the placeholder values, and keep `.env` out of Git.
3. Create or restore the local `my_hotel` database.
4. Run:

   ```bash
   flask --app app run
   ```

5. Confirm that the booking page and status page work before pushing.

## Step 3: Create PostgreSQL on Render

In the Render dashboard:

1. Choose **New > PostgreSQL**.
2. Name the database `hotel`.
3. Select the Singapore region.
4. Use the Free instance type.
5. Keep the External URL for pgAdmin and the Internal URL for the Render web service.

## Step 4: Connect pgAdmin

Create a server named `Render` and enter the host, port `5432`, maintenance database `hotel`, and the username and password from the External Database URL. On the Parameters tab, set SSL mode to `require`.

Never put the database password or Internal URL in this repository.

## Step 5: Move the database

### From an existing local hotel database

```bash
pg_dump -U postgres -O -x -d hotel -f hotel.sql
psql -d "<External Database URL>" -f hotel.sql
```

In pgAdmin, back up the local `hotel` database as Plain format, disable owner and privileges, and restore `hotel.sql` to the Render `hotel` database.

### Without a local database

Restore `hotel.sql` directly to the Render database. The file creates the `bookings` table and does not contain account credentials.

## Deploy on Render

Create a Web Service from the GitHub repository and use:

- Language: Python 3
- Region: Singapore
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn app:app`
- Environment variables: `DATABASE_URL` and `SECRET_KEY`

Set `DATABASE_URL` to the Render database's Internal Database URL. Generate `SECRET_KEY` locally with:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```
