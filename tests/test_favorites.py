def test_favorites_isolation_and_soft_delete(
    client, db_session, reader_user, other_user, sample_book
):
    client.post("/login", data={"nickname": reader_user.nickname, "password": "secret123"})
    resp = client.post(f"/api/books/{sample_book.id}/favorite")
    assert resp.status_code == 200
    assert resp.json()["is_favorite"] is True

    fav_page = client.get("/favorites")
    assert fav_page.status_code == 200
    assert sample_book.title in fav_page.text

    client.post("/logout")
    client.post("/login", data={"nickname": other_user.nickname, "password": "secret123"})
    fav_other = client.get("/favorites")
    assert fav_other.status_code == 200
    assert sample_book.title not in fav_other.text

    sample_book.is_deleted = True
    db_session.commit()
    client.post("/logout")
    client.post("/login", data={"nickname": reader_user.nickname, "password": "secret123"})
    fav_after_delete = client.get("/favorites")
    assert sample_book.title not in fav_after_delete.text
