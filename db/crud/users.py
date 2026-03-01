from sqlalchemy import select
from sqlalchemy.orm import Session
from db.models.user import User, UserSettings

SUPPORTED_LANGUAGES = {"ru", "en"}


def _normalize_language(language: str | None) -> str:
    return language if language in SUPPORTED_LANGUAGES else "ru"


def get_or_create_user(session: Session, telegram_id: int) -> User:
    user = session.execute(select(User).where(User.telegram_id == telegram_id)).scalar_one_or_none()
    if user:
        return user

    user = User(telegram_id=telegram_id)
    session.add(user)
    session.flush()  # get user.id

    # Default settings
    session.add(UserSettings(user_id=user.id, language="ru", timezone=None))
    return user


def get_user_settings(session: Session, user_id: int) -> UserSettings | None:
    return session.execute(
        select(UserSettings).where(UserSettings.user_id == user_id)
    ).scalar_one_or_none()


def update_user_settings(
    session: Session,
    user_id: int,
    language: str | None = None,
    timezone: str | None = None,
) -> UserSettings:
    settings = get_user_settings(session, user_id=user_id)
    if settings is None:
        settings = UserSettings(user_id=user_id, language="ru", timezone=None)
        session.add(settings)
        session.flush()

    if language is not None:
        settings.language = _normalize_language(language)
    if timezone is not None:
        settings.timezone = timezone

    session.add(settings)
    session.flush()
    return settings
