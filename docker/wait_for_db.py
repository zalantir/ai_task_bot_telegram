import os
import time

from sqlalchemy import create_engine


def wait_for_db() -> None:
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        raise RuntimeError("DATABASE_URL is not set")

    engine = create_engine(db_url, future=True)
    for _ in range(30):
        try:
            with engine.connect():
                return
        except Exception:
            time.sleep(2)
    raise RuntimeError("Database is not ready")


if __name__ == "__main__":
    wait_for_db()
