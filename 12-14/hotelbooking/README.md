# Grand Horizon Hotel Booking

A responsive Flask and PostgreSQL hotel booking site built for Practice 3.

## Features

- Responsive booking and reservation pages styled with Bootstrap and custom CSS.
- Check-in and check-out validation in both the browser and Flask; check-out must be later than check-in.
- PostgreSQL booking storage and a live reservation list with upcoming, in-progress, and completed statuses.
- Booking contact details are collected for the reservation but are not shown on the public status page.

## Run locally

1. Install Python dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Set `DATABASE_URL` to a PostgreSQL connection string. For the linked Neon project, the Neon CLI keeps it in `.env.local`; this file is ignored by Git and should not be shared. Alternatively, set `DATABASE_URL` in your environment. The app defaults to the local PostgreSQL database `my_hotel` at `localhost:5432`.

3. (Optional) Set `SECRET_KEY` to a persistent random value. If omitted, the app generates a key for the current run. Set `FLASK_DEBUG=1` only for local development.

4. Start the app:

   ```powershell
   python app.py
   ```

   Open <http://127.0.0.1:5000>. On startup, the app creates the `bookings` table if needed.

## Run tests

```powershell
python -m unittest discover -s tests
```

## Project files

- `app.py` — Flask routes, form validation, and PostgreSQL queries.
- `templates/` — booking and reservation status pages.
- `static/site.css` — responsive hotel styling.
- `schema.sql` — SQL definition for the bookings table.
