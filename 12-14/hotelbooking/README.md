# Hotel Booking Website (Flask + PostgreSQL)

## Project Overview
A responsive hotel booking web application built with **Flask**, **Bootstrap 5**, and **PostgreSQL**.
1. **Decorated Booking & Home Pages**: Styled with Bootstrap 5 cards, responsive tables, and navigation bar.
2. **Date Validation**: Validates that the check-out date is strictly later than the check-in date on both client-side (JavaScript) and server-side (WTForms custom validator).
3. **Live Booking Status**: Queries the PostgreSQL `bookings` table (`hotel1214_db`) and dynamically displays all current reservations on the index page.

## Setup & Run Instructions
1. **Install Dependencies**: `pip install -r requirements.txt`
2. **Database Setup**: This app is linked to the Neon project `cool-flower-71217163`. Neon CLI stores its `DATABASE_URL` in `.env.local`; the app loads it automatically. Keep `.env.local` private and out of version control. To use another database, set `DATABASE_URL` in the environment.
3. **Run the Application**: `python app.py` and visit `http://127.0.0.1:5000`. The app creates the `bookings` table if it does not exist.
