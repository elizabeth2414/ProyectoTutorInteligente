# backend/app/api/v1/docentes.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.docente import Docente

router = APIRouter(prefix="/docentes", tags=["docentes"])

@router.get("/")
async def listar_docentes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Docente))
    docentes = result.scalars().all()
    return docentes

@router.get("/{docente_id}")
async def obtener_docente(docente_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Docente).where(Docente.id == docente_id))
    docente = result.scalar_one_or_none()
    if not docente:
        raise HTTPException(status_code=404, detail="Docente no encontrado")
    return docente
