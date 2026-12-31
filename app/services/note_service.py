"""Provide business operations and validation for notes."""

from app.crud.notes_crud import NoteCRUD
from app.models import Note
from app.setting import NOTE_MAX_TITLE_LENGTH


class NoteService:
    """Create, retrieve, update, delete, and open notes.

    Every method raises ValueError when the input is invalid
    or the note does not exist.
    """

    MAX_TITLE_LENGTH = NOTE_MAX_TITLE_LENGTH

    async def create(self, title: str, content: str = "") -> Note:
        """Validate and save a new note."""
        title = self._validate_title(title)
        content = self._validate_content(content)

        return await NoteCRUD.create_note(title, content)

    async def read(self, note_id: int) -> Note:
        """Return one note without changing its view count."""
        return self._require_note(await NoteCRUD.get_note(note_id))

    async def read_all(self) -> list[Note]:
        """Return all notes."""
        return await NoteCRUD.get_all_notes()

    async def edit(
        self,
        note_id: int,
        title: str | None = None,
        content: str | None = None,
    ) -> Note:
        """Update a note. None leaves a field unchanged."""
        if title is not None:
            title = self._validate_title(title)

        if content is not None:
            content = self._validate_content(content)

        return self._require_note(
            await NoteCRUD.update_note(note_id, title, content)
        )

    async def delete(self, note_id: int) -> None:
        """Delete a note. It also disappears from every group."""
        if not await NoteCRUD.delete_note(note_id):
            raise ValueError("Note not found.")

    async def open(self, note_id: int) -> Note:
        """Return a note and add one to its view count."""
        return self._require_note(await NoteCRUD.increment_views(note_id))

    # ---------- validation ----------

    @staticmethod
    def _require_note(note: Note | None) -> Note:
        """Turn a missing note (None) into a clear error."""
        if note is None:
            raise ValueError("Note not found.")

        return note

    def _validate_title(self, title: str) -> str:
        """Return the title without surrounding spaces."""
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Note title is required.")

        title = title.strip()

        if len(title) > self.MAX_TITLE_LENGTH:
            raise ValueError("Note title cannot exceed 100 characters.")

        return title

    @staticmethod
    def _validate_content(content: str) -> str:
        """Return the content unchanged if it is a string."""
        if not isinstance(content, str):
            raise ValueError("Content must be a string.")

        return content
