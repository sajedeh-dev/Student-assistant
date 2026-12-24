from sqlalchemy import String , Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

class Base(DeclarativeBase):
    pass



class Note(Base):
    __tablename__ = "notes"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100))
    content: Mapped[str] = mapped_column(Text)



class Group(Base):
    __tablename__ = "groups"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[str] = mapped_column(Text)    




# from sqlalchemy import String, Text, ForeignKey
# from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


# class Base(DeclarativeBase):
#     pass


# class Group(Base):
#     __tablename__ = "groups"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     name: Mapped[str] = mapped_column(String(100))

#     notes: Mapped[list["Note"]] = relationship(back_populates="group")


# class Note(Base):
#     __tablename__ = "notes"

#     id: Mapped[int] = mapped_column(primary_key=True)
#     title: Mapped[str] = mapped_column(String(100))
#     content: Mapped[str] = mapped_column(Text)

#     group_id: Mapped[int] = mapped_column(ForeignKey("groups.id"))

#     group: Mapped["Group"] = relationship(back_populates="notes")