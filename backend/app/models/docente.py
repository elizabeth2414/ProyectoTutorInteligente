from sqlalchemy import Column, BigInteger, String, Date, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Docente(Base):
    __tablename__ = "docente"
    
    id = Column(BigInteger, primary_key=True, index=True)
    usuario_id = Column(BigInteger, ForeignKey("usuario.id", ondelete="CASCADE"), unique=True, nullable=False)
    especialidad = Column(String(100))
    grado_academico = Column(String(100))
    institucion = Column(String(200))
    fecha_contratacion = Column(Date)
    creado_en = Column(DateTime(timezone=True), default=datetime.utcnow)
    activo = Column(Boolean, default=True)
    
    # Relaciones
    usuario = relationship("Usuario", back_populates="docente")
    estudiantes = relationship("Estudiante", back_populates="docente")
    cursos = relationship("Curso", back_populates="docente")
    contenidos = relationship("ContenidoLectura", back_populates="docente")


class Curso(Base):
    __tablename__ = "curso"
    
    id = Column(BigInteger, primary_key=True, index=True)
    docente_id = Column(BigInteger, ForeignKey("docente.id", ondelete="CASCADE"), nullable=False)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(String)
    nivel = Column(BigInteger, nullable=False)  # 1-6
    codigo_acceso = Column(String(50), unique=True)
    fecha_creacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    activo = Column(Boolean, default=True)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    docente = relationship("Docente", back_populates="cursos")
    estudiantes = relationship("EstudianteCurso", back_populates="curso")
    contenidos = relationship("ContenidoLectura", back_populates="curso")