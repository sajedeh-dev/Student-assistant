"""Provide business operations and validation for notes."""

import uuid

from backend.services.storage import Storage


class NoteService:
    """Create, retrieve, update, delete, and open notes."""

    MAX_TITLE_LENGTH = 100

    def init(self, storage=None):
        """Initialize the service with a storage backend.

        Args:
            storage: Storage-compatible object to use. A default
                Storage instance is created when omitted.
        """
        self.storage = storage or Storage()

    def create(self, title, content=""):
        """Create and persist a note.

        Args:
            title: Required note title, limited to 100 characters.
            content: Optional note content.

        Returns:
            The created note, including its generated ID.

        Raises:
            ValueError: If the title or content is invalid.
        """
        title = self._validate_title(title)
        content = self._validate_content(content)

        notes = self.storage.get_all()

        note = {
            "id": str(uuid.uuid4()),
            "title": title,
            "content": content,
            "views": 0,
        }

        notes[note["id"]] = note
        self.storage.save_all(notes)

        return note

    def read(self, note_id=None):
        """Read all notes or retrieve one note by ID.

        Args:
            note_id: ID of the note to retrieve. If omitted,
                all notes are returned.

        Returns:
            A list of notes or a single note.

        Raises:
            ValueError: If the requested note does not exist.
        """
        notes = self.storage.get_all()

        if note_id is None:
            return list(notes.values())

        if note_id in notes:
            return notes[note_id]

        raise ValueError("Note not found.")

    def edit(self, note_id, title=None, content=None):
        """Update a note's title or content.

        Args:
            note_id: ID of the note to update.
            title: New note title, or None to leave unchanged.
            content: New content, or None to leave unchanged.

        Returns:
            The updated note.

        Raises:
            ValueError: If the note or updated fields are invalid.
        """
        notes = self.storage.get_all()

        if note_id not in notes:
            raise ValueError("Note not found.")

        note = notes[note_id]

        if title is not None:
            note["title"] = self._validate_title(title)

        if content is not None:
            note["content"] = self._validate_content(content)

        self.storage.save_all(notes)

        return note

    def delete(self, note_id):
        """Delete a note.

        Args:
            note_id: ID of the note to delete.

        Returns:
            The deleted note.

        Raises:
            ValueError: If the note does not exist.
        """
        notes = self.storage.get_all()

        if note_id not in notes:
            raise ValueError("Note not found.")

        deleted_note = notes.pop(note_id)
        self.storage.save_all(notes)

        return deleted_note

    def open(self, note_id):
        """Open a note and increment its view count.

        Args:
            note_id: ID of the note to open.

        Returns:
            The note with incremented view count.

        Raises:
            ValueError: If the note does not exist.
        """
        notes = self.storage.get_all()

        if note_id not in notes:
            raise ValueError("Note not found.")

        note = notes[note_id]
        note["views"] += 1

        self.storage.save_all(notes)

        return note

    # ---------- validation ----------

    def _validate_title(self, title):
        """Validate and normalize a note title.

        Args:
            title: Note title to validate.

        Returns:
            The title with surrounding whitespace removed.

        Raises:
            ValueError: If the title is missing or exceeds 100 characters.
        """
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Note title is required.")

        title = title.strip()

        if len(title) > self.MAX_TITLE_LENGTH:
            raise ValueError("Note title cannot exceed 100 characters.")

        return title

    def _validate_content(self, content):
        """Validate a note content.

        Args:
            content: Content to validate.

        Returns:
            The unchanged content.

        Raises:
            ValueError: If content is not a string.
        """
        if not isinstance(content, str):
            raise ValueError("Content must be a string.")

        return content