import csv
import io
import json
from sqlalchemy.orm import Session

from app.models import Book
from app.services.book_service import get_or_create_author, get_or_create_genre


def import_books_from_bytes(db: Session, filename: str, content: bytes) -> int:
    text = content.decode("utf-8-sig")
    rows: list[dict] = []

    if filename.lower().endswith(".json"):
        data = json.loads(text)
        if not isinstance(data, list):
            raise ValueError("JSON должен содержать массив объектов книг")
        rows = data
    elif filename.lower().endswith(".csv"):
        reader = csv.DictReader(io.StringIO(text))
        rows = list(reader)
    else:
        raise ValueError("Поддерживаются только файлы .csv и .json")

    imported = 0
    for row in rows:
        title = (row.get("title") or "").strip()
        first_name = (row.get("author_first_name") or "").strip()
        last_name = (row.get("author_last_name") or "").strip()
        genre_name = (row.get("genre") or row.get("genre_name") or "").strip()
        if not (title and first_name and last_name and genre_name):
            continue

        author = get_or_create_author(db, first_name, last_name)
        genre = get_or_create_genre(db, genre_name)

        exists = (
            db.query(Book)
            .filter(
                Book.title == title,
                Book.author_id == author.id,
                Book.is_deleted.is_(False),
            )
            .first()
        )
        if not exists:
            db.add(
                Book(
                    title=title,
                    author_id=author.id,
                    genre_id=genre.id,
                    read_count=int(row.get("read_count") or 0),
                    is_deleted=False,
                )
            )
            imported += 1

    db.commit()
    return imported
