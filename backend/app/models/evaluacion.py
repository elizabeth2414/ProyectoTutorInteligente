from sqlalchemy import Column, BigInteger, Integer, Float, String, Text, ForeignKey, DateTime, Boolean, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class EvaluacionLectura(Base):
    __tablename__ = "evaluacion_lectura"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    contenido_id = Column(BigInteger, ForeignKey("contenido_lectura.id", ondelete="CASCADE"), nullable=False)
    fecha_evaluacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    puntuacion_pronunciacion = Column(Float)
    velocidad_lectura = Column(Float)  # palabras por minuto
    fluidez = Column(Float)  # porcentaje
    precision_palabras = Column(Float)
    retroalimentacion_ia = Column(Text)
    audio_url = Column(String(500))
    duracion_audio = Column(Integer)  # segundos
    estado = Column(String(20), default="completado")
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    estudiante = relationship("Estudiante", back_populates="evaluaciones")
    contenido = relationship("ContenidoLectura", back_populates="evaluaciones")
    analisis = relationship("AnalisisIA", back_populates="evaluacion", uselist=False)
    intentos = relationship("IntentoLectura", back_populates="evaluacion")
    detalles = relationship("DetalleEvaluacion", back_populates="evaluacion")
    ejercicios = relationship("EjercicioPractica", back_populates="evaluacion")


class AnalisisIA(Base):
    __tablename__ = "analisis_ia"
    
    id = Column(BigInteger, primary_key=True, index=True)
    evaluacion_id = Column(BigInteger, ForeignKey("evaluacion_lectura.id", ondelete="CASCADE"), nullable=False)
    modelo_usado = Column(String(100))
    precision_global = Column(Float)
    palabras_detectadas = Column(JSONB)  # [{palabra, confianza, timestamp}]
    errores_detectados = Column(JSONB)   # {sustitucion: 5, omision: 2, ...}
    tiempo_procesamiento = Column(Float)  # segundos
    fecha_analisis = Column(DateTime(timezone=True), default=datetime.utcnow)
    palabras_por_minuto = Column(Float)
    pausas_detectadas = Column(JSONB)  # [{posicion, duracion}]
    entonacion_score = Column(Float)
    ritmo_score = Column(Float)
    
    # Relaciones
    evaluacion = relationship("EvaluacionLectura", back_populates="analisis")


class IntentoLectura(Base):
    __tablename__ = "intento_lectura"
    
    id = Column(BigInteger, primary_key=True, index=True)
    evaluacion_id = Column(BigInteger, ForeignKey("evaluacion_lectura.id", ondelete="CASCADE"), nullable=False)
    numero_intento = Column(Integer, nullable=False)
    puntuacion_pronunciacion = Column(Float)
    velocidad_lectura = Column(Float)
    fluidez = Column(Float)
    audio_url = Column(String(500))
    fecha_intento = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relaciones
    evaluacion = relationship("EvaluacionLectura", back_populates="intentos")


class DetalleEvaluacion(Base):
    __tablename__ = "detalle_evaluacion"
    
    id = Column(BigInteger, primary_key=True, index=True)
    evaluacion_id = Column(BigInteger, ForeignKey("evaluacion_lectura.id", ondelete="CASCADE"), nullable=False)
    palabra = Column(String(100), nullable=False)
    posicion_en_texto = Column(Integer, nullable=False)
    precision_pronunciacion = Column(Float)
    retroalimentacion_palabra = Column(String(300))
    timestamp_inicio = Column(Float)  # segundos desde inicio
    timestamp_fin = Column(Float)
    tipo_tokenizacion = Column(String(50))
    
    # Relaciones
    evaluacion = relationship("EvaluacionLectura", back_populates="detalles")
    errores = relationship("ErrorPronunciacion", back_populates="detalle")


class ErrorPronunciacion(Base):
    __tablename__ = "error_pronunciacion"
    
    id = Column(BigInteger, primary_key=True, index=True)
    detalle_evaluacion_id = Column(BigInteger, ForeignKey("detalle_evaluacion.id", ondelete="CASCADE"), nullable=False)
    tipo_error = Column(String(50), nullable=False)  # sustitucion, omision, insercion, puntuacion, entonacion, velocidad, fluidez
    palabra_original = Column(String(100))
    palabra_detectada = Column(String(100))
    timestamp_inicio = Column(Float)
    timestamp_fin = Column(Float)
    severidad = Column(Integer)  # 1-5
    sugerencia_correccion = Column(Text)
    
    # Relaciones
    detalle = relationship("DetalleEvaluacion", back_populates="errores")


class SesionLectura(Base):
    """Nueva tabla para tracking del flujo completo"""
    __tablename__ = "sesion_lectura"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    contenido_id = Column(BigInteger, ForeignKey("contenido_lectura.id", ondelete="CASCADE"), nullable=False)
    fase = Column(String(20), nullable=False, default="escuchando")  # escuchando, leyendo, practicando, completado
    audio_referencia_escuchado = Column(Boolean, default=False)
    intentos_lectura = Column(Integer, default=0)
    ejercicios_pendientes = Column(Integer, default=0)
    fecha_inicio = Column(DateTime(timezone=True), default=datetime.utcnow)
    fecha_completacion = Column(DateTime(timezone=True))
    tiempo_total_sesion = Column(Integer)  # segundos
    
    # Relaciones
    estudiante = relationship("Estudiante")
    contenido = relationship("ContenidoLectura")