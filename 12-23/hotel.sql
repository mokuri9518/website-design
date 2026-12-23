-- Hotel booking table and sample data for deployment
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

INSERT INTO bookings (
    guest_name,
    room_number,
    room_type,
    check_in_date,
    check_out_date,
    contact_info
)
VALUES
    ('Alex Chen', '101', '101 - Single Room ($100/night)', '2026-12-24', '2026-12-27', 'alex@example.com'),
    ('Mina Wang', '201', '201 - Executive Suite ($350/night)', '2026-12-28', '2027-01-02', 'mina@example.com');
