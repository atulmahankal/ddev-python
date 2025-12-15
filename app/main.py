from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI

from .dependencies import get_query_token, get_token_header
from .internal import admin
from .routers import items, users
from . import db

@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield

app = FastAPI(lifespan=lifespan)


app.include_router(users.router, dependencies=[Depends(get_query_token)])
app.include_router(items.router, dependencies=[Depends(get_query_token)])
app.include_router(db.router, dependencies=[Depends(get_query_token)])
app.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"],
    dependencies=[Depends(get_token_header)],
    responses={418: {"description": "I'm a teapot"}},
)


@app.get("/")
async def root():
    return {"message": "Hello Bigger Applications!"}

@app.get("/phpstatus")
@app.get("/healthz")
async def health_check():
    return {"status": "ok"}