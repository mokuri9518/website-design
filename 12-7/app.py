from flask import Flask, render_template, request, redirect, url_for
import psycopg2

app = Flask(__name__)

def get_db_connection():
    return psycopg2.connect(
        host="localhost",
        database="hotel_db",
        user="postgres",
        password="postgres"
    )

# Task 2 + 新增訂房功能：前台首頁
@app.route('/', methods=['GET', 'POST'])
def index():
    booking = None
    error = None
    success_msg = None

    if request.method == 'POST':
        action = request.form.get('action')

        # 動作 1：使用者新增訂單
        if action == 'create':
            room_number = request.form.get('room_number', '').strip()
            customer_name = request.form.get('customer_name', '').strip()
            contact_info = request.form.get('contact_info', '').strip()
            check_in_date = request.form.get('check_in_date', '').strip()
            check_out_date = request.form.get('check_out_date', '').strip()

            conn = get_db_connection()
            cur = conn.cursor()
            # 自動取得目前最大 booking_id + 1（若無資料則從 101 開始）
            cur.execute("SELECT COALESCE(MAX(booking_id), 100) + 1 FROM bookings;")
            new_id = cur.fetchone()[0]

            cur.execute("""
                INSERT INTO bookings (booking_id, room_number, customer_name, contact_info, check_in_date, check_out_date)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (new_id, room_number, customer_name, contact_info, check_in_date, check_out_date))
            conn.commit()
            cur.close()
            conn.close()

            success_msg = f"Booking created successfully! Your Booking ID is: {new_id}"

        # 動作 2：使用者查詢訂房狀態
        elif action == 'search':
            booking_id = request.form.get('booking_id', '').strip()
            
            if not booking_id.isdigit():
                error = "Invalid input: Please enter a numeric Booking ID."
            else:
                conn = get_db_connection()
                cur = conn.cursor()
                cur.execute("""
                    SELECT booking_id, room_number, customer_name, contact_info, check_in_date, check_out_date
                    FROM bookings WHERE booking_id = %s
                """, (int(booking_id),))
                booking = cur.fetchone()
                cur.close()
                conn.close()
                
                if not booking:
                    error = "Booking not found"

    return render_template('index.html', booking=booking, error=error, success_msg=success_msg)

# Task 1：Admin 後台查詢頁面
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    bookings = []
    booking_id = request.form.get('booking_id', '').strip()
    guest_name = request.form.get('guest_name', '').strip()
    start_date = request.form.get('start_date', '').strip()
    end_date = request.form.get('end_date', '').strip()

    query = "SELECT booking_id, room_number, customer_name, contact_info, check_in_date, check_out_date FROM bookings WHERE 1=1"
    params = []

    if booking_id and booking_id.isdigit():
        query += " AND booking_id = %s"
        params.append(int(booking_id))
    if guest_name:
        query += " AND customer_name ILIKE %s"
        params.append(f"%{guest_name}%")
    if start_date:
        query += " AND check_in_date >= %s"
        params.append(start_date)
    if end_date:
        query += " AND check_out_date <= %s"
        params.append(end_date)

    query += " ORDER BY booking_id ASC"

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute(query, tuple(params))
    bookings = cur.fetchall()
    cur.close()
    conn.close()

    return render_template('admin.html', bookings=bookings)

# Admin 刪除訂單路由
@app.route('/admin/delete/<int:booking_id>', methods=['POST'])
def delete_booking(booking_id):
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM bookings WHERE booking_id = %s", (booking_id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('admin'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
