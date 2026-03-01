#!/usr/bin/env sh
set -e

python /app/docker/wait_for_db.py
alembic upgrade head
python -m telegram_bot.main
