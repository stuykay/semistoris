from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.auth import create_session_token, hash_password, verify_password
from app.config import BASE_DIR, SESSION_COOKIE_NAME
from app.database import get_db
from app.models import User
from app.schemas import RegisterSchema

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html",
        context={"current_user": None, "error": None},
    )


@router.post("/login")
def login_submit(
    request: Request,
    nickname: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = (
        db.query(User)
        .filter(User.nickname == nickname.strip(), User.is_deleted.is_(False))
        .first()
    )
    if not user or not verify_password(password, user.password_hash):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"current_user": None, "error": "Неверный логин или пароль"},
            status_code=400,
        )
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=create_session_token(user.id),
        httponly=True,
        samesite="lax",
    )
    return response


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="register.html",
        context={"current_user": None, "error": None},
    )


@router.post("/register")
def register_submit(
    request: Request,
    nickname: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    try:
        data = RegisterSchema(nickname=nickname, password=password)
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"current_user": None, "error": str(exc)},
            status_code=400,
        )

    existing = db.query(User).filter(User.nickname == data.nickname).first()
    if existing:
        return templates.TemplateResponse(
            request=request,
            name="register.html",
            context={"current_user": None, "error": "Такой никнейм уже занят"},
            status_code=400,
        )

    user = User(
        nickname=data.nickname,
        password_hash=hash_password(data.password),
        role="Пользователь",
        is_deleted=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=create_session_token(user.id),
        httponly=True,
        samesite="lax",
    )
    return response


@router.post("/logout")
def logout():
    response = RedirectResponse(url="/", status_code=303)
    response.delete_cookie(SESSION_COOKIE_NAME)
    return response
