# backend/app/api/v1/contenidos.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.contenido import ContenidoLectura

router = APIRouter(prefix="/contenidos", tags=["contenidos"])

@router.get("/")
async def listar_contenidos(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ContenidoLectura))
    contenidos = result.scalars().all()
    return contenidos

@router.get("/{contenido_id}")
async def obtener_contenido(contenido_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ContenidoLectura).where(ContenidoLectura.id == contenido_id))
    contenido = result.scalar_one_or_none()
    if not contenido:
        raise HTTPException(status_code=404, detail="Contenido no encontrado")
    return contenido
