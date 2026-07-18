from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import create_engine, String, Text, Integer, ForeignKey

CONNECTION_STRING = "postgresql+psycopg2://Niki:Wur5tC1ien7@localhost:5432/sqlalchemy_db"


engine = create_engine(CONNECTION_STRING)

class Base(DeclarativeBase):
    pass

class Recipe(Base):
    __tablename__ = "recipes"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    ingredients: Mapped[str] = mapped_column(Text, nullable=False)
    instructions: Mapped[str] = mapped_column(Text, nullable=False)

    chef_id: Mapped[int] = mapped_column(Integer, ForeignKey("chefs.id"), nullable=True)
    chef: Mapped["Chef | None"] = relationship(back_populates="recipes")


class Chef(Base):
    __tablename__ = "chefs"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String, nullable=False)
    recipes: Mapped[list[Recipe]] = relationship(back_populates="chef")
