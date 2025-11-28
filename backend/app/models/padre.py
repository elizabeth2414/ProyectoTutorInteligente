from sqlalchemy import Column, BigInteger, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Padre(Base):
    __tablename__ = "padre"
    
    id = Column(BigInteger, primary_key=True, index=True)
    usuario_id = Column(BigInteger, ForeignKey("usuario.id", ondelete="SET NULL"))
    telefono_contacto = Column(String(20))
    parentesco = Column(String(20))  # padre, madre, tutor, otro
    notificaciones_activas = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), default=datetime.utcnow)
    activo = Column(Boolean, default=True)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    usuario = relationship("Usuario", back_populates="padre")
    accesos = relationship("AccesoPadre", back_populates="padre")


class AccesoPadre(Base):
    __tablename__ = "acceso_padre"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    padre_id = Column(BigInteger, ForeignKey("padre.id", ondelete="SET NULL"))
    email_padre = Column(String(255))
    rol_padre = Column(String(50), default="padre")
    puede_ver_progreso = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relaciones
    padre = relationship("Padre", back_populates="accesos")
    estudiante = relationship("Estudiante")