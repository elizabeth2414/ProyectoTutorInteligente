from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
import time
from loguru import logger

from app.core.config import settings
from app.api.v1 import (
    auth,
    estudiantes,
    docentes,
    padres,
    contenidos,
    evaluaciones,
    ejercicios,
    gamificacion
)

# Configuración de logging
logger.add(
    settings.LOG_FILE,
    rotation=settings.LOG_ROTATION,
    retention=settings.LOG_RETENTION,
    level=settings.LOG_LEVEL
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("🚀 Iniciando aplicación...")
    logger.info(f"Entorno: {settings.ENVIRONMENT}")
    logger.info(f"Base de datos: {settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}")
    try:
        from app.database import engine
        async with engine.begin() as conn:
            logger.info("✅ Conexión a base de datos establecida")
    except Exception as e:
        logger.error(f"❌ Error al conectar con la base de datos: {e}")
    import os
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    yield
    logger.info("🛑 Cerrando aplicación...")


# Crear aplicación FastAPI (solo una vez)
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API para plataforma de mejora de lectura con IA",
    lifespan=lifespan,
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Middleware para logging de requests
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    logger.info(f"➡️  {request.method} {request.url.path}")
    response = await call_next(request)
    process_time = time.time() - start_time
    logger.info(f"⬅️  {request.method} {request.url.path} - Status: {response.status_code} - Time: {process_time:.2f}s")
    return response

# Health check
@app.get("/", tags=["Health"])
async def root():
    return {"status": "ok", "app": settings.APP_NAME, "version": settings.APP_VERSION, "environment": settings.ENVIRONMENT}

@app.get("/health", tags=["Health"])
async def health_check():
    from app.database import engine
    db_status = "connected"
    try:
        async with engine.begin() as conn:
            await conn.execute("SELECT 1")
    except Exception as e:
        db_status = f"error: {str(e)}"
    return {"status": "ok", "database": db_status, "version": settings.APP_VERSION}

# Incluir routers
app.include_router(auth.router, prefix=f"{settings.API_V1_PREFIX}/auth", tags=["Autenticación"])
app.include_router(estudiantes.router, prefix=f"{settings.API_V1_PREFIX}/estudiantes", tags=["Estudiantes"])
app.include_router(docentes.router, prefix=f"{settings.API_V1_PREFIX}/docentes", tags=["Docentes"])
app.include_router(padres.router, prefix=f"{settings.API_V1_PREFIX}/padres", tags=["Padres"])
app.include_router(contenidos.router, prefix=f"{settings.API_V1_PREFIX}/contenidos", tags=["Contenidos"])
app.include_router(evaluaciones.router, prefix=f"{settings.API_V1_PREFIX}/evaluaciones", tags=["Evaluaciones"])
app.include_router(ejercicios.router, prefix=f"{settings.API_V1_PREFIX}/ejercicios", tags=["Ejercicios"])
app.include_router(gamificacion.router, prefix=f"{settings.API_V1_PREFIX}/gamificacion", tags=["Gamificación"])

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=settings.DEBUG)
