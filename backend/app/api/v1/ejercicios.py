# backend/app/api/v1/ejercicios.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.ejercicio import EjercicioPractica

router = APIRouter(prefix="/ejercicios", tags=["ejercicios"])

@router.get("/")
async def listar_ejercicios(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(EjercicioPractica))
    ejercicios = result.scalars().all()
    return ejercicios

@router.get("/{ejercicio_id}")
async def obtener_ejercicio(ejercicio_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(EjercicioPractica).where(EjercicioPractica.id == ejercicio_id))
    ejercicio = result.scalar_one_or_none()
    if not ejercicio:
        raise HTTPException(status_code=404, detail="Ejercicio no encontrado")
    return ejercicio
