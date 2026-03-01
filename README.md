# AI Task Bot (Telegram)

A simple tech demo of a Telegram bot that converts text or voice messages into structured tasks using an LLM and Whisper. It stores notes and tasks in Postgres and allows basic task management via inline buttons.

## What it demonstrates
- Telegram bot UI with RU/EN localization
- Voice-to-text transcription with Whisper
- Task extraction using an LLM (Ollama)
- Postgres persistence with SQLAlchemy + Alembic
- Docker Compose orchestration for all services

## Requirements
- Docker + Docker Compose
- A Telegram bot token

## Quick start (Docker)
1. Copy `.env.example` to `.env` and fill values (at least `BOT_TOKEN` and Postgres credentials).
2. Run Docker Compose:

```bash
docker compose up --build
```

## Configuration
All runtime configuration is provided via environment variables:

- `BOT_TOKEN` – Telegram bot token
- `DATABASE_URL` – Postgres connection string
- `POSTGRES_USER` – Postgres user (used by Docker)
- `POSTGRES_PASSWORD` – Postgres password (used by Docker)
- `POSTGRES_DB` – Postgres database name (used by Docker)
- `OLLAMA_URL` – Ollama server URL (default: `http://ollama:11434` in Docker)
- `OLLAMA_MODEL` – Ollama model name
- `OLLAMA_TIMEOUT_SECONDS` – Ollama request timeout in seconds
- `LLM_MAX_CHARS` – Max input size per request
- `CACHE_TTL_SECONDS` – LLM cache TTL in seconds
- `MAX_CACHE_ITEMS` – LLM cache size
- `REQUESTS_PER_MINUTE` – LLM rate limit
- `WHISPER_MODEL` – Whisper model (default: `small`)
- `WHISPER_DEVICE` – `cpu` or `cuda`
- `WHISPER_COMPUTE_TYPE` – e.g., `int8`, `float16`
- `WHISPER_BEAM_SIZE` – Beam size (lower is faster)

## RU/EN localization
- The bot UI and prompts are localized based on each user’s settings.
- Supported languages: `ru`, `en`.
- Voice transcription uses the same language setting.

## Notes
- Whisper models are downloaded on the first run and may take time.
- Ollama model is pulled automatically on first `docker compose up`.
