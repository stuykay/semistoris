from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from app.config import BASE_DIR
from app.database import Base, engine
from app.exceptions import http_exception_handler
from app.routers import auth_router, books_router, import_router

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Онлайн-библиотека")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "app" / "static")), name="static")
app.add_exception_handler(HTTPException, http_exception_handler)

app.include_router(auth_router.router)
app.include_router(import_router.router)
app.include_router(books_router.router)
