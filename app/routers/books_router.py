from fastapi import APIRouter, Depends, Form, HTTPException, Query, Request, status
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import BASE_DIR
from app.database import get_db
from app.dependencies import get_current_user, get_current_user_optional, require_admin
from app.models import Book, User
from app.schemas import BookFormSchema
from app.services.book_service import (
    get_book_by_id,
    get_favorite_book_ids,
    get_or_create_author,
    get_or_create_genre,
    increment_read_count,
    list_books,
    list_favorite_books,
    list_genres,
    soft_delete_book,
    toggle_favorite,
)

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


def _parse_genre_id(genre_id: str | None) -> int | None:
    if genre_id is None or genre_id.strip() == "":
        return None
    try:
        return int(genre_id)
    except ValueError:
        return None


@router.get("/")
def catalog_page(
    request: Request,
    q: str | None = None,
    genre_id: str | None = Query(default=None),
    message: str | None = None,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    parsed_genre_id = _parse_genre_id(genre_id)
    books = list_books(db, search=q, genre_id=parsed_genre_id)
    genres = list_genres(db)
    favorite_book_ids = (
        get_favorite_book_ids(db, current_user.id) if current_user else set()
    )
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "current_user": current_user,
            "books": books,
            "genres": genres,
            "search_query": q or "",
            "selected_genre_id": parsed_genre_id,
            "favorite_book_ids": favorite_book_ids,
            "message": message,
        },
    )


@router.get("/favorites")
def favorites_catalog_page(
    request: Request,
    q: str | None = None,
    genre_id: str | None = Query(default=None),
    message: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    parsed_genre_id = _parse_genre_id(genre_id)
    books = list_favorite_books(
        db,
        user_id=current_user.id,
        search=q,
        genre_id=parsed_genre_id,
    )
    genres = list_genres(db)
    favorite_book_ids = {book.id for book in books}
    return templates.TemplateResponse(
        request=request,
        name="favorites.html",
        context={
            "current_user": current_user,
            "books": books,
            "genres": genres,
            "search_query": q or "",
            "selected_genre_id": parsed_genre_id,
            "favorite_book_ids": favorite_book_ids,
            "message": message,
        },
    )


@router.get("/books/new")
def new_book_form(
    request: Request,
    current_user: User = Depends(require_admin),
):
    return templates.TemplateResponse(
        request=request,
        name="book_form.html",
        context={"current_user": current_user, "book": None, "error": None},
    )


@router.post("/books/new")
def create_book(
    request: Request,
    title: str = Form(...),
    author_first_name: str = Form(...),
    author_last_name: str = Form(...),
    genre_name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    try:
        data = BookFormSchema(
            title=title,
            author_first_name=author_first_name,
            author_last_name=author_last_name,
            genre_name=genre_name,
        )
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="book_form.html",
            context={"current_user": current_user, "book": None, "error": str(exc)},
            status_code=400,
        )

    author = get_or_create_author(db, data.author_first_name, data.author_last_name)
    genre = get_or_create_genre(db, data.genre_name)
    book = Book(
        title=data.title,
        author_id=author.id,
        genre_id=genre.id,
        read_count=0,
        is_deleted=False,
    )
    db.add(book)
    db.commit()
    return RedirectResponse(url="/?message=Книга+добавлена", status_code=303)


@router.get("/books/{book_id}")
def book_detail(
    book_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_current_user_optional),
):
    increment_read_count(db, book_id)
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    is_favorite = False
    if current_user:
        is_favorite = book.id in get_favorite_book_ids(db, current_user.id)
    return templates.TemplateResponse(
        request=request,
        name="book_detail.html",
        context={
            "current_user": current_user,
            "book": book,
            "is_favorite": is_favorite,
        },
    )


@router.get("/books/{book_id}/edit")
def edit_book_form(
    book_id: int,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return templates.TemplateResponse(
        request=request,
        name="book_form.html",
        context={"current_user": current_user, "book": book, "error": None},
    )


@router.post("/books/{book_id}/edit")
def update_book(
    book_id: int,
    request: Request,
    title: str = Form(...),
    author_first_name: str = Form(...),
    author_last_name: str = Form(...),
    genre_name: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    try:
        data = BookFormSchema(
            title=title,
            author_first_name=author_first_name,
            author_last_name=author_last_name,
            genre_name=genre_name,
        )
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="book_form.html",
            context={"current_user": current_user, "book": book, "error": str(exc)},
            status_code=400,
        )

    author = get_or_create_author(db, data.author_first_name, data.author_last_name)
    genre = get_or_create_genre(db, data.genre_name)
    book.title = data.title
    book.author_id = author.id
    book.genre_id = genre.id
    db.commit()
    return RedirectResponse(url=f"/books/{book.id}", status_code=303)


@router.post("/books/{book_id}/delete")
def delete_book(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    soft_delete_book(db, book)
    return RedirectResponse(url="/?message=Книга+удалена", status_code=303)


@router.post("/api/books/{book_id}/favorite")
def api_toggle_favorite(
    book_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    book = get_book_by_id(db, book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Книга не найдена",
        )
    is_fav = toggle_favorite(db, user_id=current_user.id, book_id=book_id)
    return JSONResponse(
        {
            "book_id": book_id,
            "is_favorite": is_fav,
            "message": "Добавлено в избранное" if is_fav else "Удалено из избранного",
        }
    )
