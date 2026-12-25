import pytest
from pydantic import ValidationError

from app.schemas import RegisterSchema


def test_email_template_validation():
    ok = RegisterSchema(nickname="user_ok", password="secret123", email="user@domain")
    assert ok.email == "user@domain"

    with pytest.raises(ValidationError):
        RegisterSchema(nickname="user_bad", password="secret123", email="invalid-email")
