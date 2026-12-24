
"""
CRUD operations for Note model.
"""

from sqlalchemy import select

from app.db import SessionLocal
from app.models import Note


class NoteCRUD:
    """Manage CRUD operations for Note model."""

    # CREATE
    @staticmethod
    async def create_note(title: str, content: str) -> Note:
        """Create a new note."""

        # ایجاد Session برای ارتباط با دیتابیس
        async with SessionLocal() as session:

            # ساخت یک نمونه جدید از مدل Note
            note = Note(
                title=title,
                content=content
            )

            # اضافه کردن Note به Session
            session.add(note)

            # ذخیره تغییرات در دیتابیس
            await session.commit()

            # دریافت اطلاعات به‌روز شده، مانند ID
            await session.refresh(note)

            return note

    # READ
    @staticmethod
    async def get_note(note_id: int) -> Note | None:
        """Retrieve a note by ID."""

        async with SessionLocal() as session:

            # جستجوی Note بر اساس ID
            result = await session.execute(
                select(Note).where(Note.id == note_id)
            )

            # برگرداندن Note یا None
            return result.scalar_one_or_none()

    # UPDATE
    @staticmethod
    async def update_note(
        note_id: int,
        title: str,
        content: str
    ) -> Note | None:
        """Update an existing note."""

        async with SessionLocal() as session:

            # پیدا کردن Note موردنظر
            result = await session.execute(
                select(Note).where(Note.id == note_id)
            )

            note = result.scalar_one_or_none()

            # بررسی وجود Note
            if note is None:
                return None

            # اعمال تغییرات روی فیلدهای Note
            note.title = title
            note.content = content

            # ذخیره تغییرات در دیتابیس
            await session.commit()
            await session.refresh(note)

            return note


        # READ ALL
        @staticmethod
        async def get_all_notes() -> list[Note]:
            """Retrieve all notes from the database."""

            # ایجاد Session برای ارتباط با دیتابیس
            async with SessionLocal() as session:

                # دریافت تمام رکوردهای جدول Note
                result = await session.execute(
                    select(Note)
                )

                # استخراج تمام Noteها به‌صورت لیست
                return list(result.scalars().all())

    # DELETE
    @staticmethod
    async def delete_note(note_id: int) -> bool:
        """Delete a note by ID."""

        async with SessionLocal() as session:

            # پیدا کردن Note موردنظر
            result = await session.execute(
                select(Note).where(Note.id == note_id)
            )

            note = result.scalar_one_or_none()

            # اگر Note پیدا نشد، حذف ناموفق است
            if note is None:
                return False

            # حذف Note از دیتابیس
            await session.delete(note)
            await session.commit()

            return True
