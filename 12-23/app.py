import os
from contextlib import closing
from pathlib import Path

import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from flask import Flask, current_app, render_template, redirect, url_for, flash
from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, DateField, SelectField
from wtforms.validators import DataRequired, Length, ValidationError

app = Flask(__name__)

# Load local environment values without overriding deployment environment variables.
load_dotenv(Path(__file__).with_name('.env'))
load_dotenv(Path(__file__).with_name('.env.local'))
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or os.urandom(32)

# PostgreSQL 連線設定 (請依本機或雲端資料庫帳密修改，或設定環境變數 DATABASE_URL)
DATABASE_URL = os.environ.get(
    'DATABASE_URL',
    'postgresql://postgres:postgres@localhost:5432/my_hotel'
)

# 房型選項清單
ROOMS = [
    ('', 'Choose your room'),
    ('101', '101 - Single Room ($100/night)'),
    ('102', '102 - Double Room ($160/night)'),
    ('103', '103 - Deluxe Room ($240/night)'),
    ('201', '201 - Executive Suite ($350/night)')
]
ROOM_MAP = dict(ROOMS)

def get_db_connection():
    """建立並回傳 PostgreSQL 資料庫連線"""
    return psycopg2.connect(DATABASE_URL)

def init_db():
    """若資料表尚未建立則自動初始化"""
    with closing(get_db_connection()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS bookings (
                        id SERIAL PRIMARY KEY,
                        guest_name VARCHAR(100) NOT NULL,
                        room_number VARCHAR(20) NOT NULL,
                        room_type VARCHAR(50) NOT NULL,
                        check_in_date DATE NOT NULL,
                        check_out_date DATE NOT NULL,
                        contact_info VARCHAR(150) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    );
                """)

try:
    init_db()
except psycopg2.Error:
    app.logger.exception('Could not initialize the bookings table')

class BookingForm(FlaskForm):
    """訂房表單與後端驗證邏輯 (Objective 2)"""
    guest_name = StringField(
        'Guest Name',
        validators=[DataRequired(), Length(max=100)]
    )
    room_number = SelectField('Room Selection', choices=ROOMS, validators=[DataRequired()])
    check_in_date = DateField('Check-In Date', format='%Y-%m-%d', validators=[DataRequired()])
    check_out_date = DateField('Check-Out Date', format='%Y-%m-%d', validators=[DataRequired()])
    contact_info = StringField(
        'Contact Information (Email / Phone)',
        validators=[DataRequired(), Length(max=150)]
    )
    submit = SubmitField('Confirm Booking')

    # 自訂後端驗證：退房日期必須晚於入住日期
    def validate_check_out_date(self, field):
        if self.check_in_date.data and field.data:
            if field.data <= self.check_in_date.data:
                raise ValidationError('Check-out date must be later than the check-in date.')

@app.route('/')
def index():
    """首頁：查詢 PostgreSQL 並顯示目前所有訂房狀態 (Objective 3)"""
    bookings = []
    db_error = None
    try:
        with closing(get_db_connection()) as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute("""
                    SELECT id, guest_name, room_number, room_type,
                           check_in_date, check_out_date,
                           CASE
                               WHEN check_out_date <= CURRENT_DATE THEN 'Completed'
                               WHEN check_in_date <= CURRENT_DATE THEN 'In progress'
                               ELSE 'Upcoming'
                           END AS status
                    FROM bookings
                    ORDER BY check_in_date ASC, id DESC;
                """)
                bookings = cur.fetchall()
    except psycopg2.Error:
        current_app.logger.exception('Unable to load hotel booking status')
        db_error = 'Booking status is temporarily unavailable. Please try again later.'
    return render_template('index.html', bookings=bookings, db_error=db_error)

@app.route('/booking', methods=['GET', 'POST'])
def booking():
    """訂房頁面：驗證日期並將資料寫入 PostgreSQL (Objective 1 & 2)"""
    form = BookingForm()
    if form.validate_on_submit():
        room_code = form.room_number.data
        room_label = ROOM_MAP.get(room_code, room_code)
        try:
            with closing(get_db_connection()) as conn:
                with conn:
                    with conn.cursor() as cur:
                        cur.execute("""
                            INSERT INTO bookings (
                                guest_name, room_number, room_type,
                                check_in_date, check_out_date, contact_info
                            )
                            VALUES (%s, %s, %s, %s, %s, %s);
                        """, (
                            form.guest_name.data,
                            room_code,
                            room_label,
                            form.check_in_date.data,
                            form.check_out_date.data,
                            form.contact_info.data
                        ))
            flash('Booking confirmed! Your reservation has been saved.', 'success')
            return redirect(url_for('index'))
        except psycopg2.Error:
            current_app.logger.exception('Unable to save hotel booking')
            flash('We could not save your booking. Please try again later.', 'danger')
    return render_template('booking.html', form=form)

if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1')

