from sqlalchemy import Column, BigInteger, Integer, String, Text, Date, Boolean, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Estudiante(Base):
    __tablename__ = "estudiante"
    
    id = Column(BigInteger, primary_key=True, index=True)
    usuario_id = Column(BigInteger, ForeignKey("usuario.id", ondelete="SET NULL"))
    docente_id = Column(BigInteger, ForeignKey("docente.id", ondelete="CASCADE"), nullable=False)
    fecha_nacimiento = Column(Date, nullable=False)
    nivel_educativo = Column(Integer, nullable=False)
    necesidades_especiales = Column(Text)
    avatar_url = Column(String(500))
    configuracion = Column(JSONB, default={"sonidos": True, "animaciones": True, "dificultad": "media"})
    creado_en = Column(DateTime(timezone=True), server_default=func.now())
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    activo = Column(Boolean, default=True)
    deleted_at = Column(DateTime(timezone=True))
    transferible = Column(Boolean, default=True)
    
    # Relaciones
    usuario = relationship("Usuario", back_populates="estudiante")
    docente = relationship("Docente", back_populates="estudiantes")
    nivel = relationship("NivelEstudiante", back_populates="estudiante", uselist=False)
    cursos = relationship("EstudianteCurso", back_populates="estudiante")
    evaluaciones = relationship("EvaluacionLectura", back_populates="estudiante")
    ejercicios = relationship("EjercicioPractica", back_populates="estudiante")
    actividades = relationship("ProgresoActividad", back_populates="estudiante")
    recompensas = relationship("RecompensaEstudiante", back_populates="estudiante")
    misiones = relationship("MisionDiaria", back_populates="estudiante")
    historial_puntos = relationship("HistorialPuntos", back_populates="estudiante")


class NivelEstudiante(Base):
    __tablename__ = "nivel_estudiante"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), unique=True, nullable=False)
    nivel_actual = Column(Integer, nullable=False, default=1)
    puntos_totales = Column(Integer, nullable=False, default=0)
    puntos_nivel_actual = Column(Integer, nullable=False, default=0)
    puntos_para_siguiente_nivel = Column(Integer, nullable=False, default=1000)
    lecturas_completadas = Column(Integer, default=0)
    actividades_completadas = Column(Integer, default=0)
    racha_actual = Column(Integer, default=0)
    racha_maxima = Column(Integer, default=0)
    fecha_actualizacion = Column(DateTime(timezone=True), server_default=func.now())

    # Relaciones
    estudiante = relationship("Estudiante", back_populates="nivel")
