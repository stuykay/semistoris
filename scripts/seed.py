from sqlalchemy import text
from app import models

from app.auth import hash_password
from app.database import Base, SessionLocal, engine


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        users_data = [
            ("admin_demo", "admin12345", "Администратор"),
            ("reader_demo", "reader12345", "Пользователь"),
            ("reader_anna", "anna12345", "Пользователь"),
        ]
        for nickname, raw_password, role in users_data:
            exists = db.execute(
                text("SELECT id FROM users WHERE nickname = :nickname"),
                {"nickname": nickname},
            ).fetchone()
            if not exists:
                db.execute(
                    text(
                        """
                        INSERT INTO users (nickname, password_hash, role, is_deleted, deleted_at)
                        VALUES (:nickname, :password_hash, :role, FALSE, NULL)
                        """
                    ),
                    {
                        "nickname": nickname,
                        "password_hash": hash_password(raw_password),
                        "role": role,
                    },
                )

        genres_data = [
            ("Фантастика", "Научная фантастика и антиутопии"),
            ("Классика", "Классическая художественная литература"),
            ("Детектив", "Детективные и криминальные романы"),
        ]
        genre_ids = {}
        for g_name, g_desc in genres_data:
            g_row = db.execute(
                text("SELECT id, is_deleted FROM genres WHERE name = :name"),
                {"name": g_name},
            ).fetchone()
            if g_row:
                genre_ids[g_name] = g_row[0]
                if g_row[1]:
                    db.execute(
                        text(
                            "UPDATE genres SET is_deleted = FALSE, deleted_at = NULL WHERE id = :id"
                        ),
                        {"id": g_row[0]},
                    )
            else:
                new_id = db.execute(
                    text(
                        """
                        INSERT INTO genres (name, description, is_deleted, deleted_at)
                        VALUES (:name, :description, FALSE, NULL)
                        RETURNING id
                        """
                    ),
                    {"name": g_name, "description": g_desc},
                ).scalar_one()
                genre_ids[g_name] = new_id

        authors_data = [
            ("Айзек", "Азимов", 1920, "Американский писатель-фантаст"),
            ("Фёдор", "Достоевский", 1821, "Русский писатель"),
            ("Агата", "Кристи", 1890, "Английская писательница"),
        ]
        author_ids = {}
        for first_name, last_name, birth_year, bio in authors_data:
            row = db.execute(
                text(
                    """
                    SELECT id FROM authors
                    WHERE first_name = :first_name
                      AND last_name = :last_name
                      AND is_deleted = FALSE
                    """
                ),
                {"first_name": first_name, "last_name": last_name},
            ).fetchone()
            if row:
                author_ids[last_name] = row[0]
            else:
                new_id = db.execute(
                    text(
                        """
                        INSERT INTO authors (first_name, last_name, birth_year, biography, is_deleted, deleted_at)
                        VALUES (:first_name, :last_name, :birth_year, :biography, FALSE, NULL)
                        RETURNING id
                        """
                    ),
                    {
                        "first_name": first_name,
                        "last_name": last_name,
                        "birth_year": birth_year,
                        "biography": bio,
                    },
                ).scalar_one()
                author_ids[last_name] = new_id

        books_data = [
            ("Основание", "Азимов", "Фантастика", 12),
            ("Я, робот", "Азимов", "Фантастика", 7),
            ("Преступление и наказание", "Достоевский", "Классика", 19),
            ("Убийство в Восточном экспрессе", "Кристи", "Детектив", 5),
        ]
        for title, author_last, genre_name, read_count in books_data:
            author_id = author_ids.get(author_last)
            genre_id = genre_ids.get(genre_name)
            if not author_id or not genre_id:
                continue
            exists = db.execute(
                text(
                    """
                    SELECT id FROM books
                    WHERE title = :title
                      AND author_id = :author_id
                      AND is_deleted = FALSE
                    """
                ),
                {"title": title, "author_id": author_id},
            ).fetchone()
            if not exists:
                db.execute(
                    text(
                        """
                        INSERT INTO books (author_id, genre_id, title, read_count, is_deleted, deleted_at)
                        VALUES (:author_id, :genre_id, :title, :read_count, FALSE, NULL)
                        """
                    ),
                    {
                        "author_id": author_id,
                        "genre_id": genre_id,
                        "title": title,
                        "read_count": read_count,
                    },
                )

        db.commit()
        print("Seed completed successfully.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
