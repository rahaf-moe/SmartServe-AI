
import os
import psycopg
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():

    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is missing.")

    return psycopg.connect(
        DATABASE_URL,
        row_factory=dict_row
    )


def refresh_slots():

    today = datetime.now(
        ZoneInfo("Asia/Amman")
    ).date()

    times = ["10:00", "12:00", "12:30", "15:00"]

    with get_connection() as conn:

        services = conn.execute(
            "SELECT service_id FROM services"
        ).fetchall()

        for day in range(7):

            current_date = today + timedelta(days=day)

            available = (
                0 if current_date.weekday() == 5 else 1
            )

            for service in services:

                for time in times:

                    conn.execute(
                        """
                        INSERT INTO slots
                        (service_id, date, time, is_available)
                        VALUES (%s, %s, %s, %s)
                        ON CONFLICT
                        (service_id, date, time)
                        DO NOTHING
                        """,
                        (
                            service["service_id"],
                            current_date.isoformat(),
                            time,
                            available
                        )
                    )


def init_database():

    refresh_slots()

    print(
        "Neon database is ready!",
        flush=True
    )


if __name__ == "__main__":
    init_database()
