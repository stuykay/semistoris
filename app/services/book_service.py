from datetime import datetime, timezone
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models import Author, Book, Favorite, Genre


def list_genres(db: Session) -> list[Genre]:
    return (
        db.query(Genre)
        .filter(Genre.is_deleted.is_(False))
        .order_by(Genre.name.asc())
        .all()
    )


def get_or_create_genre(db: Session, name: str, description: str | None = None) -> Genre:
    clean_name = name.strip()
    genre = db.query(Genre).filter(Genre.name == clean_name).first()
    if genre:
        if genre.is_deleted:
            genre.is_deleted = False
            genre.deleted_at = None
            db.flush()
        return genre
    genre = Genre(name=clean_name, description=description, is_deleted=False)
    db.add(genre)
    db.flush()
    return genre


def get_or_create_author(
    db: Session,
    first_name: str,
    last_name: str,
    birth_year: int | None = None,
    biography: str | None = None,
) -> Author:
    author = (
        db.query(Author)
        .filter(
            Author.first_name == first_name.strip(),
            Author.last_name == last_name.strip(),
            Author.is_deleted.is_(False),
        )
        .first()
    )
    if author:
        return author
    author = Author(
        first_name=first_name.strip(),
        last_name=last_name.strip(),
        birth_year=birth_year,
        biography=biography,
        is_deleted=False,
    )
    db.add(author)
    db.flush()
    return author


def list_books(
    db: Session,
    search: str | None = None,
    genre_id: int | None = None,
) -> list[Book]:
    query = (
        db.query(Book)
        .join(Author, Book.author_id == Author.id)
        .join(Genre, Book.genre_id == Genre.id)
        .options(joinedload(Book.author), joinedload(Book.genre))
        .filter(
            Book.is_deleted.is_(False),
            Author.is_deleted.is_(False),
            Genre.is_deleted.is_(False),
        )
    )
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Book.title.ilike(pattern),
                Author.first_name.ilike(pattern),
                Author.last_name.ilike(pattern),
                Genre.name.ilike(pattern),
            )
        )
    if genre_id is not None:
        query = query.filter(Book.genre_id == genre_id)
    return query.order_by(Book.title.asc()).all()


def get_favorite_book_ids(db: Session, user_id: int) -> set[int]:
    rows = (
        db.query(Favorite.book_id)
        .filter(Favorite.user_id == user_id, Favorite.is_deleted.is_(False))
        .all()
    )
    return {row[0] for row in rows}


def list_favorite_books(
    db: Session,
    user_id: int,
    search: str | None = None,
    genre_id: int | None = None,
) -> list[Book]:
    query = (
        db.query(Book)
        .join(Favorite, Favorite.book_id == Book.id)
        .join(Author, Book.author_id == Author.id)
        .join(Genre, Book.genre_id == Genre.id)
        .options(joinedload(Book.author), joinedload(Book.genre))
        .filter(
            Favorite.user_id == user_id,
            Favorite.is_deleted.is_(False),
            Book.is_deleted.is_(False),
            Author.is_deleted.is_(False),
            Genre.is_deleted.is_(False),
        )
    )
    if search and search.strip():
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Book.title.ilike(pattern),
                Author.first_name.ilike(pattern),
                Author.last_name.ilike(pattern),
                Genre.name.ilike(pattern),
            )
        )
    if genre_id is not None:
        query = query.filter(Book.genre_id == genre_id)
    return query.order_by(Favorite.id.desc(), Book.title.asc()).all()


def get_book_by_id(db: Session, book_id: int) -> Book | None:
    return (
        db.query(Book)
        .join(Author, Book.author_id == Author.id)
        .join(Genre, Book.genre_id == Genre.id)
        .options(joinedload(Book.author), joinedload(Book.genre))
        .filter(
            Book.id == book_id,
            Book.is_deleted.is_(False),
            Author.is_deleted.is_(False),
            Genre.is_deleted.is_(False),
        )
        .first()
    )


def soft_delete_book(db: Session, book: Book) -> None:
    book.is_deleted = True
    book.deleted_at = datetime.now(timezone.utc).replace(tzinfo=None)
    db.commit()


def toggle_favorite(db: Session, user_id: int, book_id: int) -> bool:
    fav = (
        db.query(Favorite)
        .filter(Favorite.user_id == user_id, Favorite.book_id == book_id)
        .first()
    )
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    if fav is None:
        fav = Favorite(
            user_id=user_id,
            book_id=book_id,
            is_deleted=False,
            deleted_at=None,
        )
        db.add(fav)
        db.commit()
        return True

    if fav.is_deleted:
        fav.is_deleted = False
        fav.deleted_at = None
        db.commit()
        return True

    fav.is_deleted = True
    fav.deleted_at = now
    db.commit()
    return False

def increment_read_count(db: Session, book_id: int) -> None:
    db.query(Book).filter(
        Book.id == book_id,
        Book.is_deleted.is_(False),
    ).update(
        {Book.read_count: Book.read_count + 1},
        synchronize_session=False,
    )
    db.commit()