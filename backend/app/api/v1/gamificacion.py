# backend/app/api/v1/gamificacion.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.gamificacion import Recompensa

router = APIRouter(prefix="/gamificacion", tags=["gamificacion"])

@router.get("/recompensas")
async def listar_recompensas(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Recompensa))
    recompensas = result.scalars().all()
    return recompensas

@router.get("/recompensas/{recompensa_id}")
async def obtener_recompensa(recompensa_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Recompensa).where(Recompensa.id == recompensa_id))
    recompensa = result.scalar_one_or_none()
    if not recompensa:
        raise HTTPException(status_code=404, detail="Recompensa no encontrada")
    return recompensa
