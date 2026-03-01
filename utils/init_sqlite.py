import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import os

# чтобы точно использовать sqlite
os.environ["DATABASE_URL"] = "sqlite:///./dev.db"

from db.engine import engine  # noqa: E402
from db.base import Base  # noqa: E402

# важно импортнуть модели, иначе Base не "узнает" таблицы
from db.models.user import User  # noqa: F401,E402
from db.models.task import Task  # noqa: F401,E402
from db.models.note import Note  # noqa: F401,E402  (если есть)

Base.metadata.create_all(bind=engine)
print("OK: tables created in dev.db")
