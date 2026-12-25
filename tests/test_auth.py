def test_register_login_logout(client):
    resp = client.post(
        "/register",
        data={"nickname": "new_reader", "password": "password123"},
        follow_redirects=True,
    )
    assert resp.status_code == 200
    assert "new_reader" in resp.text

    logout_resp = client.post("/logout", follow_redirects=True)
    assert logout_resp.status_code == 200
    assert "Вход" in logout_resp.text

    login_resp = client.post(
        "/login",
        data={"nickname": "new_reader", "password": "password123"},
        follow_redirects=True,
    )
    assert login_resp.status_code == 200
    assert "new_reader" in login_resp.text
