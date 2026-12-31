"""Provide business operations and validation for groups."""

from app.crud.groups_crud import GroupCRUD
from app.crud.notes_crud import NoteCRUD
from app.models import Group
from app.setting import GROUP_MAX_NAME_LENGTH


class GroupService:
    """Create, retrieve, update, and delete groups.

    Every method raises ValueError when the input is invalid
    or the group does not exist.
    """

    MAX_NAME_LENGTH = GROUP_MAX_NAME_LENGTH

    async def create(self, name: str, description: str = "") -> Group:
        """Validate and save a new group. Names must be unique."""
        name = self._validate_name(name)
        description = self._validate_description(description)
        await self._check_name_is_free(name)

        return await GroupCRUD.create_group(name, description)

    async def read(self, group_id: int) -> Group:
        """Return one group with its notes."""
        return self._require_group(await GroupCRUD.get_group(group_id))

    async def read_all(self) -> list[Group]:
        """Return all groups with their notes."""
        return await GroupCRUD.get_all_groups()

    async def edit(
        self,
        group_id: int,
        name: str | None = None,
        description: str | None = None,
    ) -> Group:
        """Update a group. None leaves a field unchanged."""
        if name is not None:
            name = self._validate_name(name)
            await self._check_name_is_free(name, ignore_group_id=group_id)

        if description is not None:
            description = self._validate_description(description)

        return self._require_group(
            await GroupCRUD.update_group(group_id, name, description)
        )

    async def delete(self, group_id: int) -> None:
        """Delete a group without deleting its notes."""
        if not await GroupCRUD.delete_group(group_id):
            raise ValueError("Group not found.")

    async def add_note(self, group_id: int, note_id: int) -> Group:
        """Add an existing note to a group.

        A note can belong to multiple groups, but it can only
        appear once in each group.
        """
        group = await self.read(group_id)

        if await NoteCRUD.get_note(note_id) is None:
            raise ValueError("Note not found.")

        if any(note.id == note_id for note in group.notes):
            raise ValueError("Note already exists in this group.")

        return self._require_group(await GroupCRUD.add_note(group_id, note_id))

    async def remove_note(self, group_id: int, note_id: int) -> Group:
        """Remove a note from a group without deleting the note."""
        group = await self.read(group_id)

        if all(note.id != note_id for note in group.notes):
            raise ValueError("Note not found in this group.")

        return self._require_group(
            await GroupCRUD.remove_note(group_id, note_id)
        )

    # ---------- validation ----------

    @staticmethod
    def _require_group(group: Group | None) -> Group:
        """Turn a missing group (None) into a clear error."""
        if group is None:
            raise ValueError("Group not found.")

        return group

    @staticmethod
    async def _check_name_is_free(
        name: str, ignore_group_id: int | None = None
    ) -> None:
        """Raise ValueError if another group already uses this name."""
        group = await GroupCRUD.get_group_by_name(name)

        if group is not None and group.id != ignore_group_id:
            raise ValueError("Group name already exists.")

    def _validate_name(self, name: str) -> str:
        """Return the name without surrounding spaces."""
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Group name is required.")

        name = name.strip()

        if len(name) > self.MAX_NAME_LENGTH:
            raise ValueError("Group name cannot exceed 50 characters.")

        return name

    @staticmethod
    def _validate_description(description: str) -> str:
        """Return the description unchanged if it is a string."""
        if not isinstance(description, str):
            raise ValueError("Description must be a string.")

        return description
