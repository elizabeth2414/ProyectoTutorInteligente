# backend/app/api/v1/padres.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.padre import Padre

router = APIRouter(prefix="/padres", tags=["padres"])

@router.get("/")
async def listar_padres(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Padre))
    padres = result.scalars().all()
    return padres

@router.get("/{padre_id}")
async def obtener_padre(padre_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Padre).where(Padre.id == padre_id))
    padre = result.scalar_one_or_none()
    if not padre:
        raise HTTPException(status_code=404, detail="Padre no encontrado")
    return padre
