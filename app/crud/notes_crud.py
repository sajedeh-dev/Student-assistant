"""
CRUD operations for Note model.
"""

from sqlalchemy import select, update

from app.db import SessionLocal
from app.models import Note


class NoteCRUD:
    """Manage CRUD operations for Note model."""

    # CREATE
    @staticmethod
    async def create_note(title: str, content: str = "") -> Note:
        """Create a new note."""

        # ایجاد Session برای ارتباط با دیتابیس
        async with SessionLocal() as session:

            # ساخت یک نمونه جدید از مدل Note
            note = Note(title=title, content=content)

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

    # READ ALL
    @staticmethod
    async def get_all_notes() -> list[Note]:
        """Retrieve all notes from the database."""

        async with SessionLocal() as session:

            # بدون order_by، ترتیب نتایج در PostgreSQL تضمینی نیست
            result = await session.execute(select(Note).order_by(Note.id))

            # استخراج تمام Noteها به‌صورت لیست
            return list(result.scalars().all())

    # UPDATE
    @staticmethod
    async def update_note(
        note_id: int,
        title: str | None = None,
        content: str | None = None,
    ) -> Note | None:
        """Update an existing note. None leaves a field unchanged."""

        async with SessionLocal() as session:

            # پیدا کردن Note موردنظر
            result = await session.execute(
                select(Note).where(Note.id == note_id)
            )

            note = result.scalar_one_or_none()

            # بررسی وجود Note
            if note is None:
                return None

            # اعمال تغییرات فقط روی فیلدهایی که مقدار گرفته‌اند
            if title is not None:
                note.title = title

            if content is not None:
                note.content = content

            # ذخیره تغییرات در دیتابیس
            await session.commit()
            await session.refresh(note)

            return note

    # UPDATE (views)
    @staticmethod
    async def increment_views(note_id: int) -> Note | None:
        """Add one to the view count of a note."""

        async with SessionLocal() as session:

            # جمع زدن داخل خود دیتابیس انجام می‌شود تا
            # اگر دو نفر همزمان باز کردند، هیچ بازدیدی گم نشود
            result = await session.execute(
                update(Note)
                .where(Note.id == note_id)
                .values(views=Note.views + 1)
                .returning(Note)
            )

            note = result.scalar_one_or_none()
            await session.commit()

            return note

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
