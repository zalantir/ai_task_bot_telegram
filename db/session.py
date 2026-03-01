from contextlib import contextmanager
from typing import Generator

from sqlalchemy.orm import Session

from db.engine import SessionLocal

@contextmanager
def get_session() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
