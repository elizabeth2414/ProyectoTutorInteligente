from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from jose import jwt
from datetime import timedelta, datetime
from passlib.context import CryptContext

from app.core.config import settings
from app.database import get_db
from app.models.usuario import Usuario
from app.schemas.user import UserCreate, UserOut

router = APIRouter(prefix="/auth", tags=["auth"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


@router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_db)):
    # Buscar usuario por email
    result = await db.execute(select(Usuario).where(Usuario.email == form_data.username))
    usuario = result.scalar_one_or_none()

    if not usuario or not pwd_context.verify(form_data.password, usuario.password_hash):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")

    # Generar token JWT
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": usuario.email, "exp": expire}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return {"access_token": token, "token_type": "bearer"}


@router.post("/register", response_model=UserOut)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    # Verificar si el email ya existe
    result = await db.execute(select(Usuario).where(Usuario.email == user.email))
    existing_user = result.scalar_one_or_none()
    if existing_user:
        raise HTTPException(status_code=400, detail="El correo ya está registrado")

    # Crear usuario
    hashed_password = pwd_context.hash(user.password)
    nuevo_usuario = Usuario(
        email=user.email,
        password_hash=hashed_password,
        nombre=user.nombre,
        apellido=user.apellido,
        activo=True,
    )
    db.add(nuevo_usuario)
    await db.flush()
    await db.refresh(nuevo_usuario)

    # Generar token JWT
    expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": nuevo_usuario.email, "exp": expire}
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

    return {
        "id": nuevo_usuario.id,
        "email": nuevo_usuario.email,
        "nombre": nuevo_usuario.nombre,
        "apellido": nuevo_usuario.apellido,
        "activo": nuevo_usuario.activo,
        "access_token": token,
        "token_type": "bearer"
    }
