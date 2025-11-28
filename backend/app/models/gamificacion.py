from sqlalchemy import Column, BigInteger, Integer, String, Text, Boolean, DateTime, Date, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class Recompensa(Base):
    __tablename__ = "recompensa"
    
    id = Column(BigInteger, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(Text)
    tipo = Column(String(50), nullable=False)  # insignia, puntos, desbloqueo, avatar, trofeo
    puntos_requeridos = Column(Integer)
    nivel_requerido = Column(Integer)
    lectura_id = Column(BigInteger, ForeignKey("contenido_lectura.id", ondelete="SET NULL"))
    imagen_url = Column(String(500))
    rareza = Column(String(20), default="comun")  # comun, raro, epico, legendario
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relaciones
    estudiantes = relationship("RecompensaEstudiante", back_populates="recompensa")


class RecompensaEstudiante(Base):
    __tablename__ = "recompensa_estudiante"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    recompensa_id = Column(BigInteger, ForeignKey("recompensa.id", ondelete="CASCADE"), nullable=False)
    fecha_obtencion = Column(DateTime(timezone=True), default=datetime.utcnow)
    visto = Column(Boolean, default=False)
    
    # Relaciones
    estudiante = relationship("Estudiante", back_populates="recompensas")
    recompensa = relationship("Recompensa", back_populates="estudiantes")


class MisionDiaria(Base):
    __tablename__ = "mision_diaria"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    tipo_mision = Column(String(100))
    objetivo = Column(Integer)
    progreso = Column(Integer, default=0)
    completada = Column(Boolean, default=False)
    recompensa_puntos = Column(Integer, default=50)
    fecha = Column(Date, default=datetime.utcnow)


class HistorialPuntos(Base):
    __tablename__ = "historial_puntos"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    motivo = Column(String(200))
    puntos = Column(Integer)
    fecha = Column(DateTime(timezone=True), default=datetime.utcnow)