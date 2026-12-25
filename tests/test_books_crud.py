def test_catalog_empty_genre_id_does_not_fail(client, sample_book):
    resp = client.get("/?genre_id=")
    assert resp.status_code == 200
    assert sample_book.title in resp.text


def test_reader_cannot_create_or_delete_book(client, reader_user, sample_book):
    client.post("/login", data={"nickname": reader_user.nickname, "password": "secret123"})

    create_resp = client.post(
        "/books/new",
        data={
            "title": "Запрещённая книга",
            "author_first_name": "Пётр",
            "author_last_name": "Иванов",
            "genre_name": "Детектив",
        },
    )
    assert create_resp.status_code == 403

    del_resp = client.post(f"/books/{sample_book.id}/delete")
    assert del_resp.status_code == 403


def test_admin_create_and_soft_delete_book(client, admin_user, db_session):
    client.post("/login", data={"nickname": admin_user.nickname, "password": "secret123"})

    create_resp = client.post(
        "/books/new",
        data={
            "title": "Новая книга",
            "author_first_name": "Анна",
            "author_last_name": "Смирнова",
            "genre_name": "Классика",
        },
        follow_redirects=True,
    )
    assert create_resp.status_code == 200
    assert "Новая книга" in create_resp.text

    from app.models import Book

    book = db_session.query(Book).filter(Book.title == "Новая книга").first()
    assert book is not None

    del_resp = client.post(f"/books/{book.id}/delete", follow_redirects=True)
    assert del_resp.status_code == 200
    db_session.refresh(book)
    assert book.is_deleted is True
    assert book.deleted_at is not None
