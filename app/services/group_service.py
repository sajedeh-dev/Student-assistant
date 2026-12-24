"""Provide business operations and validation for groups."""

import uuid

from backend.services.storage import Storage


class GroupService:
    """Create, retrieve, update, and delete groups."""

    MAX_NAME_LENGTH = 50

    def init(self, storage=None):
        """Initialize the service with a storage backend.

        Args:
            storage: Storage-compatible object to use. A default
                Storage instance is created when omitted.
        """
        self.storage = storage or Storage()

    def create(self, name, description=""):
        """Create and persist a group.

        Args:
            name: Required group name, limited to 50 characters.
            description: Optional group description.

        Returns:
            The created group, including its generated ID.

        Raises:
            ValueError: If the name or description is invalid,
                or the name already exists.
        """
        name = self._validate_name(name)
        description = self._validate_description(description)

        groups = self.storage.get_groups()

        if self._name_exists(name):
            raise ValueError("Group name already exists.")

        group = {
            "id": str(uuid.uuid4()),
            "name": name,
            "description": description,
            "note_ids": [],
        }

        groups[group["id"]] = group
        self.storage.save_groups(groups)

        return group

    def read(self, group_id=None):
        """Read all groups or retrieve one group by ID.

        Args:
            group_id: ID of the group to retrieve. If omitted,
                all groups are returned.

        Returns:
            A list of groups or a single group.

        Raises:
            ValueError: If the requested group does not exist.
        """
        groups = self.storage.get_groups()

        if group_id is None:
            return list(groups.values())

        if group_id in groups:
            return groups[group_id]

        raise ValueError("Group not found.")

    def edit(self, group_id, name=None, description=None):
        """Update a group's name or description.

        Args:
            group_id: ID of the group to update.
            name: New group name, or None to leave unchanged.
            description: New description, or None to leave unchanged.

        Returns:
            The updated group.

        Raises:
            ValueError: If the group or updated fields are invalid,
                or the new name already exists.
        """
        groups = self.storage.get_groups()

        if group_id not in groups:
            raise ValueError("Group not found.")

        group = groups[group_id]

        if name is not None:
            name = self._validate_name(name)

            if group["name"].casefold() != name.casefold():
                if self._name_exists(name):
                    raise ValueError("Group name already exists.")

            group["name"] = name

        if description is not None:
            group["description"] = self._validate_description(description)

        self.storage.save_groups(groups)

        return group

    def delete(self, group_id):
        """Delete a group without deleting its notes.

        Args:
            group_id: ID of the group to delete.

        Returns:
            The deleted group.

        Raises:
            ValueError: If the group does not exist.
        """
        groups = self.storage.get_groups()

        if group_id not in groups:
            raise ValueError("Group not found.")

        deleted_group = groups.pop(group_id)
        self.storage.save_groups(groups)

        return deleted_group

    def add_note(self, group_id, note_id):
        """Add an existing note to a group.

        A note can belong to multiple groups, but it can only
        appear once in each group.

        Args:
            group_id: ID of the target group.
            note_id: ID of the note to add.

        Returns:
            The updated group.

        Raises:
            ValueError: If the group or note does not exist,
                or the note is already in the group.
        """
        groups = self.storage.get_groups()
        notes = self.storage.get_all()

        if group_id not in groups:
            raise ValueError("Group not found.")

        if note_id not in notes:
            raise ValueError("Note not found.")

        group = groups[group_id]

        if note_id in group["note_ids"]:
            raise ValueError("Note already exists in this group.")

        group["note_ids"].append(note_id)

        self.storage.save_groups(groups)

        return group

    def remove_note(self, group_id, note_id):
        """Remove a note from a group without deleting the note.

        Args:
            group_id: ID of the group.
            note_id: ID of the note to remove.

        Returns:
            The updated group.

        Raises:
            ValueError: If the group or note membership does not exist.
        """
        groups = self.storage.get_groups()

        if group_id not in groups:
            raise ValueError("Group not found.")

        group = groups[group_id]

        if note_id not in group["note_ids"]:
            raise ValueError("Note not found in this group.")

        group["note_ids"].remove(note_id)

        self.storage.save_groups(groups)

        return group

    # ---------- validation ----------

    def _validate_name(self, name):
        """Validate and normalize a group name.

        Args:
            name: Group name to validate.

        Returns:
            The name with surrounding whitespace removed.

        Raises:
            ValueError: If the name is missing or exceeds 50 characters.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("Group name is required.")

        name = name.strip()

        if len(name) > self.MAX_NAME_LENGTH:
            raise ValueError("Group name cannot exceed 50 characters.")

        return name

    def _validate_description(self, description):
        """Validate a group description.

        Args:
            description: Description to validate.

        Returns:
            The unchanged description.

        Raises:
            ValueError: If description is not a string.
        """
        if not isinstance(description, str):
            raise ValueError("Description must be a string.")

        return description

    def _name_exists(self, name):
        """Check whether a group name already exists.

        Comparison is case-insensitive.

        Args:
            name: Group name to check.

        Returns:
            True if the name already exists, otherwise False.
        """
        groups = self.storage.get_groups()

        return any(
            group["name"].casefold() == name.casefold()
            for group in groups.values()
        )