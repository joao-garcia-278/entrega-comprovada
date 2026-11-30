"""Entrega Comprovada — aplicação FastAPI.

Rodar:  uvicorn app.main:app --reload
Docs da API: http://localhost:8000/docs
"""

import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .database import Base, engine
from .routers import lojas, motorista, rastreio, sac

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="Entrega Comprovada — Brasil Web Transportes",
        description="Nenhuma baixa sem evidência: foto, GPS em geocerca e PIN do cliente.",
        version="0.1.0",
        lifespan=lifespan,
    )
    app.include_router(lojas.router)
    app.include_router(motorista.router)
    app.include_router(sac.router)
    app.include_router(rastreio.router)
    app.include_router(rastreio.dev)
    app.mount("/", StaticFiles(directory=STATIC_DIR, html=True), name="static")
    return app


app = create_app()
