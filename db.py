import pymysql
from datetime import datetime


class BookingDAO:
    def __init__(self):
        self.conn = pymysql.connect(
            host="localhost",
            user="root",
            password="root",
            database="hotel",
            cursorclass=pymysql.cursors.DictCursor
        )

    def add_booking(self, data: dict):
        with self.conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO bookings
                (last_name, first_name, email, service, price, check_in, check_out, days, total, created_at)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                data["last_name"],
                data["first_name"],
                data["email"],
                data["service"],
                data["price"],
                data["check_in"],
                data["check_out"],
                data["days"],
                data["total"],
                datetime.now()
            ))
        self.conn.commit()

    def get_all(self):
        with self.conn.cursor() as cursor:
            cursor.execute("""
                SELECT last_name, first_name, email, service,
                       days, total, check_in, check_out, created_at
                FROM bookings
                ORDER BY id DESC
            """)
            return cursor.fetchall()