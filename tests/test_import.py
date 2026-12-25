def test_admin_import_csv_and_json(client, admin_user):
    client.post("/login", data={"nickname": admin_user.nickname, "password": "secret123"})

    csv_payload = (
        "title,author_first_name,author_last_name,genre,read_count\n"
        "CSV Книга,Сергей,Орлов,Фантастика,3\n"
    ).encode("utf-8")
    resp_csv = client.post(
        "/books/import",
        files={"file": ("books.csv", csv_payload, "text/csv")},
        follow_redirects=True,
    )
    assert resp_csv.status_code == 200
    assert "CSV Книга" in resp_csv.text

    json_payload = (
        '[{"title": "JSON Книга", "author_first_name": "Ольга", '
        '"author_last_name": "Ким", "genre": "Детектив", "read_count": 1}]'
    ).encode("utf-8")
    resp_json = client.post(
        "/books/import",
        files={"file": ("books.json", json_payload, "application/json")},
        follow_redirects=True,
    )
    assert resp_json.status_code == 200
    assert "JSON Книга" in resp_json.text
