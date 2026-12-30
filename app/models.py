from sqlalchemy import Column, ForeignKey, Index, String, Table, Text, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


class Base(DeclarativeBase):
    pass


# جدول واسط رابطه many-to-many بین گروه و یادداشت.
# کلید اصلی دوتایی اجازه نمی‌دهد یک یادداشت دو بار در یک گروه ثبت شود.
# CASCADE: با حذف گروه یا یادداشت، فقط همین ارتباط هم حذف می‌شود.
group_notes = Table(
    "group_notes",
    Base.metadata,
    Column("group_id", ForeignKey("groups.id", ondelete="CASCADE"), primary_key=True),
    Column("note_id", ForeignKey("notes.id", ondelete="CASCADE"), primary_key=True),
)


class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str] = mapped_column(Text)
    # server_default باعث می‌شود یادداشت‌های قبلی هم مقدار 0 بگیرند.
    views: Mapped[int] = mapped_column(default=0, server_default="0")

    def __repr__(self) -> str:
        return f"Note(id={self.id}, title={self.title!r}, views={self.views})"


class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50))
    description: Mapped[str] = mapped_column(Text)

    # selectin: یادداشت‌ها همراه گروه خوانده می‌شوند؛
    # در حالت async نمی‌شود آن‌ها را بعداً و خودکار (lazy) خواند.
    notes: Mapped[list[Note]] = relationship(
        secondary=group_notes, lazy="selectin", order_by=Note.id
    )

    # یکتا بودن نام گروه بدون توجه به حروف بزرگ و کوچک.
    __table_args__ = (Index("uq_groups_name_lower", func.lower(name), unique=True),)

    def __repr__(self) -> str:
        return f"Group(id={self.id}, name={self.name!r}, notes={len(self.notes)})"
