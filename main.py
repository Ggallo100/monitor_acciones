from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import logging
import os

from database import engine
import models
from routers import portfolio, monitoring

# Crear base de datos
models.Base.metadata.create_all(bind=engine)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Monitor de Acciones - Day Trading")

# Permitir CORS para el frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rutas API
app.include_router(portfolio.router, prefix="/api")
app.include_router(monitoring.router, prefix="/api")

# Montar frontend web local
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def read_root():
    return FileResponse("static/index.html")

import notifier

scheduler = AsyncIOScheduler()

@app.on_event("startup")
async def startup_event():
    logger.info("Iniciando Monitor de Acciones - Perfil Day Trading")
    # Tareas programadas: Reportes WhatsApp a las 9:30, 10:00, 12:00 y 15:00 EST
    scheduler.add_job(notifier.create_and_send_portfolio_report, 'cron', hour=9, minute=30, timezone='America/New_York')
    scheduler.add_job(notifier.create_and_send_portfolio_report, 'cron', hour=10, minute=0, timezone='America/New_York')
    scheduler.add_job(notifier.create_and_send_portfolio_report, 'cron', hour=12, minute=0, timezone='America/New_York')
    scheduler.add_job(notifier.create_and_send_portfolio_report, 'cron', hour=15, minute=0, timezone='America/New_York')
    scheduler.start()
