# backend/app/api/v1/estudiantes.py

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete
from app.database import get_db
from app.models.estudiante import Estudiante
from app.schemas.estudiante import EstudianteBase, EstudianteCreate, EstudianteUpdate

router = APIRouter(prefix="/estudiantes", tags=["estudiantes"])

# ============================
# LISTAR TODOS LOS ESTUDIANTES
# ============================
@router.get("/", response_model=list[EstudianteBase])
async def listar_estudiantes(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Estudiante))
    estudiantes = result.scalars().all()
    return estudiantes

# ============================
# OBTENER UN ESTUDIANTE POR ID
# ============================
@router.get("/{estudiante_id}", response_model=EstudianteBase)
async def obtener_estudiante(estudiante_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Estudiante).where(Estudiante.id == estudiante_id))
    estudiante = result.scalar_one_or_none()
    if not estudiante:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")
    return estudiante

# ============================
# CREAR UN NUEVO ESTUDIANTE
# ============================
@router.post("/", response_model=EstudianteBase, status_code=status.HTTP_201_CREATED)
async def crear_estudiante(estudiante: EstudianteCreate, db: AsyncSession = Depends(get_db)):
    nuevo_estudiante = Estudiante(**estudiante.dict())
    db.add(nuevo_estudiante)
    await db.commit()
    await db.refresh(nuevo_estudiante)
    return nuevo_estudiante

# ============================
# ACTUALIZAR UN ESTUDIANTE
# ============================
@router.put("/{estudiante_id}", response_model=EstudianteBase)
async def actualizar_estudiante(estudiante_id: int, estudiante: EstudianteUpdate, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Estudiante).where(Estudiante.id == estudiante_id))
    estudiante_db = result.scalar_one_or_none()
    if not estudiante_db:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    for key, value in estudiante.dict(exclude_unset=True).items():
        setattr(estudiante_db, key, value)

    await db.commit()
    await db.refresh(estudiante_db)
    return estudiante_db

# ============================
# ELIMINAR UN ESTUDIANTE
# ============================
@router.delete("/{estudiante_id}", status_code=status.HTTP_204_NO_CONTENT)
async def eliminar_estudiante(estudiante_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Estudiante).where(Estudiante.id == estudiante_id))
    estudiante_db = result.scalar_one_or_none()
    if not estudiante_db:
        raise HTTPException(status_code=404, detail="Estudiante no encontrado")

    await db.delete(estudiante_db)
    await db.commit()
    return None
