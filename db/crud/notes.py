from sqlalchemy.orm import Session

from db.models.note import Note


def create_note(
        session: Session,
        user_id: int,
        source: str,
        raw_text: str,
        llm_model: str,
        llm_prompt_version: str = "v1",
) -> Note:
    note = Note(
        user_id=user_id,
        source=source,
        raw_text=raw_text,
        llm_model=llm_model,
        llm_prompt_version=llm_prompt_version,
    )
    session.add(note)
    session.flush()
    return note
