from sqlalchemy import (
    String,
    Text,
    DateTime,
    UniqueConstraint
)

from sqlalchemy.orm import Mapped, mapped_column

from database.db_connection import Base, engine


# News Article Model
class NewsArticle(Base):

    __tablename__ = "news_articles"

    # Primary Key
    article_id: Mapped[str] = mapped_column(
        String(64),
        primary_key=True
    )

    # Article Information
    title: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    content: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # URLs
    url: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    image_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    source_url: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    # Publication Information
    published_at: Mapped[DateTime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    source: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    keyword: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True
    )

    collected_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    # Metadata
    language: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True
    )

    country: Mapped[str | None] = mapped_column(
        String(10),
        nullable=True
    )

    # Prevent duplicate article URLs
    __table_args__ = (
        UniqueConstraint(
            "url",
            name="uq_news_articles_url"
        ),
    )


# Create database tables
def create_tables():

    Base.metadata.create_all(bind=engine)

    print("Database tables created successfully!")


if __name__ == "__main__":

    create_tables()