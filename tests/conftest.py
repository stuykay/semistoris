import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.auth import hash_password
from app.database import Base, get_db
from app.main import app
from app.models import Author, Book, Genre, User


@pytest.fixture()
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


@pytest.fixture()
def reader_user(db_session):
    user = User(
        nickname="reader_test",
        password_hash=hash_password("secret123"),
        role="Пользователь",
        is_deleted=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def other_user(db_session):
    user = User(
        nickname="reader_other",
        password_hash=hash_password("secret123"),
        role="Пользователь",
        is_deleted=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def admin_user(db_session):
    user = User(
        nickname="admin_test",
        password_hash=hash_password("secret123"),
        role="Администратор",
        is_deleted=False,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user


@pytest.fixture()
def sample_book(db_session):
    author = Author(first_name="Иван", last_name="Тестов", is_deleted=False)
    genre = Genre(name="Фантастика", is_deleted=False)
    db_session.add_all([author, genre])
    db_session.flush()

    book = Book(
        title="Тестовая книга",
        author_id=author.id,
        genre_id=genre.id,
        read_count=0,
        is_deleted=False,
    )
    db_session.add(book)
    db_session.commit()
    db_session.refresh(book)
    return book
