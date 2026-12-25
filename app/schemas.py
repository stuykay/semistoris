from pydantic import BaseModel, Field, field_validator


class RegisterSchema(BaseModel):
    nickname: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6, max_length=128)
    email: str | None = None

    @field_validator("nickname")
    @classmethod
    def strip_nickname(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Никнейм не может быть пустым")
        return cleaned


class BookFormSchema(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    author_first_name: str = Field(..., min_length=1, max_length=100)
    author_last_name: str = Field(..., min_length=1, max_length=100)
    genre_name: str = Field(..., min_length=1, max_length=100)

    @field_validator("title", "author_first_name", "author_last_name", "genre_name")
    @classmethod
    def not_blank(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Поле не может быть пустым")
        return cleaned
