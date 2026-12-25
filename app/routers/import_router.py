from fastapi import APIRouter, Depends, File, Request, UploadFile
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.config import BASE_DIR
from app.database import get_db
from app.dependencies import require_admin
from app.models import User
from app.services.file_import import import_books_from_bytes

router = APIRouter()
templates = Jinja2Templates(directory=str(BASE_DIR / "app" / "templates"))


@router.get("/books/import")
def import_page(
    request: Request,
    current_user: User = Depends(require_admin),
):
    return templates.TemplateResponse(
        request=request,
        name="import_books.html",
        context={"current_user": current_user, "error": None},
    )


@router.post("/books/import")
async def import_submit(
    request: Request,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    try:
        content = await file.read()
        count = import_books_from_bytes(db, file.filename or "", content)
        return RedirectResponse(url=f"/?message=Импортировано+книг:+{count}", status_code=303)
    except Exception as exc:
        return templates.TemplateResponse(
            request=request,
            name="import_books.html",
            context={"current_user": current_user, "error": str(exc)},
            status_code=400,
        )
