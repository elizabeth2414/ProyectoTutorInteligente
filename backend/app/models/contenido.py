from sqlalchemy import Column, BigInteger, Integer, String, Text, Boolean, DateTime, ForeignKey, ARRAY
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from datetime import datetime

from app.database import Base


class CategoriaLectura(Base):
    __tablename__ = "categoria_lectura"
    
    id = Column(BigInteger, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    descripcion = Column(Text)
    edad_minima = Column(Integer, nullable=False)
    edad_maxima = Column(Integer, nullable=False)
    color = Column(String(7), default="#3498db")
    icono = Column(String(100))
    activo = Column(Boolean, default=True)
    creado_en = Column(DateTime(timezone=True), default=datetime.utcnow)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    contenidos = relationship("ContenidoLectura", back_populates="categoria")


class ContenidoLectura(Base):
    __tablename__ = "contenido_lectura"
    
    id = Column(BigInteger, primary_key=True, index=True)
    curso_id = Column(BigInteger, ForeignKey("curso.id", ondelete="SET NULL"))
    docente_id = Column(BigInteger, ForeignKey("docente.id", ondelete="SET NULL"))
    categoria_id = Column(BigInteger, ForeignKey("categoria_lectura.id", ondelete="SET NULL"))
    titulo = Column(String(300), nullable=False)
    contenido = Column(Text, nullable=False)
    audio_url = Column(String(500))
    duracion_audio = Column(Integer)  # segundos
    nivel_dificultad = Column(Integer, nullable=False)  # 1-5
    edad_recomendada = Column(Integer, nullable=False)  # 5-12
    palabras_clave = Column(ARRAY(Text))
    etiquetas = Column(JSONB, default=[])
    por_defecto = Column(Boolean, default=False)
    publico = Column(Boolean, default=False)
    fecha_creacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow)
    activo = Column(Boolean, default=True)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    curso = relationship("Curso", back_populates="contenidos")
    docente = relationship("Docente", back_populates="contenidos")
    categoria = relationship("CategoriaLectura", back_populates="contenidos")
    evaluaciones = relationship("EvaluacionLectura", back_populates="contenido")
    actividades = relationship("Actividad", back_populates="contenido")


class Actividad(Base):
    __tablename__ = "actividad"
    
    id = Column(BigInteger, primary_key=True, index=True)
    contenido_id = Column(BigInteger, ForeignKey("contenido_lectura.id", ondelete="CASCADE"), nullable=False)
    tipo = Column(String(50), nullable=False)  # sopa_letras, completar_palabras, preguntas, etc.
    titulo = Column(String(200), nullable=False)
    descripcion = Column(Text)
    configuracion = Column(JSONB, nullable=False)
    puntos_maximos = Column(Integer, nullable=False)
    tiempo_estimado = Column(Integer)  # minutos
    dificultad = Column(Integer)  # 1-3
    activo = Column(Boolean, default=True)
    fecha_creacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    contenido = relationship("ContenidoLectura", back_populates="actividades")
    preguntas = relationship("Pregunta", back_populates="actividad")
    progresos = relationship("ProgresoActividad", back_populates="actividad")


class Pregunta(Base):
    __tablename__ = "pregunta"
    
    id = Column(BigInteger, primary_key=True, index=True)
    actividad_id = Column(BigInteger, ForeignKey("actividad.id", ondelete="CASCADE"), nullable=False)
    texto_pregunta = Column(Text, nullable=False)
    tipo_respuesta = Column(String(50), nullable=False)
    opciones = Column(JSONB)
    respuesta_correcta = Column(Text)
    puntuacion = Column(Integer, nullable=False)
    explicacion = Column(Text)
    orden = Column(Integer, nullable=False, default=1)
    
    # Relaciones
    actividad = relationship("Actividad", back_populates="preguntas")


class ProgresoActividad(Base):
    __tablename__ = "progreso_actividad"
    
    id = Column(BigInteger, primary_key=True, index=True)
    estudiante_id = Column(BigInteger, ForeignKey("estudiante.id", ondelete="CASCADE"), nullable=False)
    actividad_id = Column(BigInteger, ForeignKey("actividad.id", ondelete="CASCADE"), nullable=False)
    puntuacion = Column(Integer, nullable=False)
    fecha_completacion = Column(DateTime(timezone=True), default=datetime.utcnow)
    intentos = Column(Integer, default=1)
    tiempo_completacion = Column(Integer)  # segundos
    errores_cometidos = Column(Integer, default=0)
    respuestas = Column(JSONB)
    deleted_at = Column(DateTime(timezone=True))
    
    # Relaciones
    estudiante = relationship("Estudiante", back_populates="actividades")
    actividad = relationship("Actividad", back_populates="progresos")