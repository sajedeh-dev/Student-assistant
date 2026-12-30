"""
CRUD operations for Group model.
"""

from sqlalchemy import func, select

from app.db import SessionLocal
from app.models import Group, Note


class GroupCRUD:
    """Manage CRUD operations for Group model."""

    # CREATE
    @staticmethod
    async def create_group(name: str, description: str = "") -> Group:
        """Create a new group without any notes."""

        async with SessionLocal() as session:

            group = Group(name=name, description=description, notes=[])
            session.add(group)
            await session.commit()

            return group

    # READ
    @staticmethod
    async def get_group(group_id: int) -> Group | None:
        """Retrieve a group and its notes by ID."""

        async with SessionLocal() as session:
            return await session.get(Group, group_id)

    @staticmethod
    async def get_group_by_name(name: str) -> Group | None:
        """Retrieve a group by name, ignoring upper/lower case."""

        async with SessionLocal() as session:

            result = await session.execute(
                select(Group).where(func.lower(Group.name) == func.lower(name))
            )

            return result.scalar_one_or_none()

    # READ ALL
    @staticmethod
    async def get_all_groups() -> list[Group]:
        """Retrieve all groups and their notes."""

        async with SessionLocal() as session:

            result = await session.execute(select(Group).order_by(Group.id))

            return list(result.scalars().all())

    # UPDATE
    @staticmethod
    async def update_group(
        group_id: int,
        name: str | None = None,
        description: str | None = None,
    ) -> Group | None:
        """Update an existing group. None leaves a field unchanged."""

        async with SessionLocal() as session:

            group = await session.get(Group, group_id)

            if group is None:
                return None

            if name is not None:
                group.name = name

            if description is not None:
                group.description = description

            await session.commit()

            return group

    # DELETE
    @staticmethod
    async def delete_group(group_id: int) -> bool:
        """Delete a group. Its notes are not deleted."""

        async with SessionLocal() as session:

            group = await session.get(Group, group_id)

            if group is None:
                return False

            await session.delete(group)
            await session.commit()

            return True

    # GROUP <-> NOTE
    @staticmethod
    async def add_note(group_id: int, note_id: int) -> Group | None:
        """Link a note to a group. Return None if either is missing."""

        async with SessionLocal() as session:

            # هر دو باید در همین Session خوانده شوند تا بتوان وصلشان کرد
            group = await session.get(Group, group_id)
            note = await session.get(Note, note_id)

            if group is None or note is None:
                return None

            # SQLAlchemy خودش یک ردیف در جدول group_notes می‌سازد
            group.notes.append(note)
            await session.commit()

            return group

    @staticmethod
    async def remove_note(group_id: int, note_id: int) -> Group | None:
        """Unlink a note from a group. The note itself is not deleted."""

        async with SessionLocal() as session:

            group = await session.get(Group, group_id)

            if group is None:
                return None

            group.notes = [note for note in group.notes if note.id != note_id]
            await session.commit()

            return group
