from sqlalchemy import Column, BigInteger, String, Boolean, DateTime, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Usuario(Base):
    __tablename__ = "usuario"
    
    id = Column(BigInteger, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    nombre = Column(String(100), nullable=False)
    apellido = Column(String(100), nullable=False)
    
    fecha_creacion = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    ultimo_login = Column(DateTime(timezone=True))
    intentos_login = Column(Integer, default=0)
    bloqueado = Column(Boolean, default=False)
    activo = Column(Boolean, default=True)
    deleted_at = Column(DateTime(timezone=True))
    
    # Seguridad
    otp_secret = Column(String(255))
    otp_habilitado = Column(Boolean, default=False)

    # Relaciones
    roles = relationship("app.models.usuario_rol.UsuarioRol", back_populates="usuario", cascade="all, delete-orphan")
    docente = relationship("Docente", back_populates="usuario", uselist=False)
    estudiante = relationship("Estudiante", back_populates="usuario", uselist=False)
    padre = relationship("Padre", back_populates="usuario", uselist=False)
    sesiones = relationship("SesionUsuario", back_populates="usuario", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Usuario {self.id} - {self.email}>"
