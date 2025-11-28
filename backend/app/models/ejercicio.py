from sqlalchemy import Column, BigInteger, Integer, String, Text, Boolean, DateTime, ForeignKey, Float, ARRAY
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class EjercicioPractica(Base):
    __tablename__ = "ejercicio_practica"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    evaluacion_id = Column(BigInteger, ForeignKey("evaluacion_lectura.id", ondelete="CASCADE"), nullable=False)
    tipo_ejercicio = Column(String(50), nullable=False)  # palabras_aisladas, oraciones, ritmo, entonacion, puntuacion
    palabras_objetivo = Column(ARRAY(Text), nullable=False)
    texto_practica = Column(Text, nullable=False)
    dificultad = Column(Integer)  # 1-3
    completado = Column(Boolean, default=False)
    intentos = Column(Integer, default=0)
    fecha_creacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    fecha_completacion = Column(DateTime(timezone=True))
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    estudiante = relationship("Estudiante", back_populates="ejercicios")
    evaluacion = relationship("EvaluacionLectura", back_populates="ejercicios")
    resultados = relationship("ResultadoEjercicio", back_populates="ejercicio")
    fragmentos = relationship("FragmentoPractica", back_populates="ejercicio")


class FragmentoPractica(Base):
    __tablename__ = "fragmento_practica"
    
    id = Column(BigInteger, primary_key=True, index=True)
    ejercicio_id = Column(BigInteger, ForeignKey("ejercicio_practica.id", ondelete="CASCADE"), nullable=False)
    texto_fragmento = Column(Text, nullable=False)
    posicion_inicio = Column(Integer, nullable=False)
    posicion_fin = Column(Integer, nullable=False)
    tipo_error_asociado = Column(String(50))
    completado = Column(Boolean, default=False)
    mejora_lograda = Column(Boolean, default=False)
    
    # Relaciones
    ejercicio = relationship("EjercicioPractica", back_populates="fragmentos")


class ResultadoEjercicio(Base):
    __tablename__ = "resultado_ejercicio"
    
    id = Column(BigInteger, primary_key=True, index=True)
    ejercicio_id = Column(BigInteger, ForeignKey("ejercicio_practica.id", ondelete="CASCADE"), nullable=False)
    puntuacion = Column(Float)
    audio_url = Column(String(500))
    retroalimentacion_ia = Column(Text)
    errores_corregidos = Column(Integer, default=0)
    tiempo_practica = Column(Integer)  # segundos
    fecha_completacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    
    # Relaciones
    ejercicio = relationship("EjercicioPractica", back_populates="resultados")