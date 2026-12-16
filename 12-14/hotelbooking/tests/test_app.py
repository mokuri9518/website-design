import unittest
from datetime import date
from unittest.mock import patch

from app import app


class FakeCursor:
    def __init__(self, connection):
        self.connection = connection

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def execute(self, query, parameters=None):
        if query.lstrip().startswith('INSERT'):
            self.connection.inserted = parameters

    def fetchall(self):
        return self.connection.rows


class FakeConnection:
    def __init__(self, rows=None):
        self.rows = rows or []
        self.inserted = None
        self.closed = False

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        return False

    def cursor(self, cursor_factory=None):
        return FakeCursor(self)

    def close(self):
        self.closed = True


class HotelBookingAppTests(unittest.TestCase):
    def setUp(self):
        self.original_config = {
            'TESTING': app.config.get('TESTING', False),
            'WTF_CSRF_ENABLED': app.config.get('WTF_CSRF_ENABLED', True),
        }
        app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
        self.client = app.test_client()

    def tearDown(self):
        app.config.update(self.original_config)

    def test_rejects_checkout_on_or_before_checkin(self):
        invalid_dates = [
            ('2026-12-20', '2026-12-20'),
            ('2026-12-20', '2026-12-19'),
        ]
        for check_in, check_out in invalid_dates:
            with self.subTest(check_in=check_in, check_out=check_out):
                with patch('app.get_db_connection') as connect:
                    response = self.client.post('/booking', data={
                        'guest_name': 'Alex Chen',
                        'room_number': '101',
                        'check_in_date': check_in,
                        'check_out_date': check_out,
                        'contact_info': 'alex@example.com',
                    })

                self.assertEqual(response.status_code, 200)
                self.assertIn(
                    b'Check-out date must be later than the check-in date.',
                    response.data,
                )
                connect.assert_not_called()

    def test_requires_an_explicit_room_choice(self):
        with patch('app.get_db_connection') as connect:
            response = self.client.post('/booking', data={
                'guest_name': 'Alex Chen',
                'room_number': '',
                'check_in_date': '2026-12-20',
                'check_out_date': '2026-12-22',
                'contact_info': 'alex@example.com',
            })

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Choose your room', response.data)
        connect.assert_not_called()

    def test_saves_valid_booking(self):
        connection = FakeConnection()
        with patch('app.get_db_connection', return_value=connection):
            response = self.client.post('/booking', data={
                'guest_name': 'Alex Chen',
                'room_number': '101',
                'check_in_date': '2026-12-20',
                'check_out_date': '2026-12-22',
                'contact_info': 'alex@example.com',
            })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(connection.inserted[0], 'Alex Chen')
        self.assertEqual(connection.inserted[1], '101')
        self.assertEqual(connection.inserted[3], date(2026, 12, 20))
        self.assertTrue(connection.closed)

    def test_index_renders_live_status_without_contact_details(self):
        connection = FakeConnection(rows=[
            {
                'id': 12,
                'guest_name': 'Alex Chen',
                'room_type': '101 - Single Room ($100/night)',
                'check_in_date': date(2026, 12, 20),
                'check_out_date': date(2026, 12, 22),
                'status': 'Upcoming',
            },
            {
                'id': 13,
                'guest_name': 'Sam Lee',
                'room_type': '102 - Double Room ($160/night)',
                'check_in_date': date(2026, 12, 10),
                'check_out_date': date(2026, 12, 12),
                'status': 'Completed',
            },
        ])
        with patch('app.get_db_connection', return_value=connection):
            response = self.client.get('/')

        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Upcoming', response.data)
        self.assertIn(b'Completed', response.data)
        self.assertNotIn(b'Contact Info', response.data)
        self.assertTrue(connection.closed)


if __name__ == '__main__':
    unittest.main()
