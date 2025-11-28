from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime


# ========================================
# CATEGORÍA
# ========================================
class CategoriaBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = None
    edad_minima: int = Field(..., ge=5, le=12)
    edad_maxima: int = Field(..., ge=5, le=12)
    color: str = Field(default="#3498db", pattern="^#[0-9A-Fa-f]{6}$")
    icono: Optional[str] = None


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    edad_minima: Optional[int] = Field(None, ge=5, le=12)
    edad_maxima: Optional[int] = Field(None, ge=5, le=12)
    color: Optional[str] = Field(None, pattern="^#[0-9A-Fa-f]{6}$")
    icono: Optional[str] = None
    activo: Optional[bool] = None


class CategoriaResponse(CategoriaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    activo: bool
    creado_en: datetime
    total_contenidos: int = 0


# ========================================
# CONTENIDO LECTURA
# ========================================
class ContenidoBase(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=300)
    contenido: str = Field(..., min_length=10)
    nivel_dificultad: int = Field(..., ge=1, le=5)
    edad_recomendada: int = Field(..., ge=5, le=12)
    palabras_clave: Optional[List[str]] = None
    etiquetas: Optional[List[str]] = None


class ContenidoCreate(ContenidoBase):
    curso_id: Optional[int] = None
    docente_id: Optional[int] = None
    categoria_id: Optional[int] = None
    audio_url: Optional[str] = None
    publico: bool = False
    por_defecto: bool = False


class ContenidoUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, max_length=300)
    contenido: Optional[str] = Field(None, min_length=10)
    audio_url: Optional[str] = None
    nivel_dificultad: Optional[int] = Field(None, ge=1, le=5)
    edad_recomendada: Optional[int] = Field(None, ge=5, le=12)
    palabras_clave: Optional[List[str]] = None
    etiquetas: Optional[List[str]] = None
    categoria_id: Optional[int] = None
    publico: Optional[bool] = None
    activo: Optional[bool] = None


class ContenidoResponse(ContenidoBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    curso_id: Optional[int] = None
    docente_id: Optional[int] = None
    categoria_id: Optional[int] = None
    audio_url: Optional[str] = None
    duracion_audio: Optional[int] = None
    por_defecto: bool
    publico: bool
    fecha_creacion: datetime
    fecha_actualizacion: datetime
    activo: bool
    
    # Información adicional
    nombre_categoria: Optional[str] = None
    total_evaluaciones: int = 0
    promedio_puntuacion: Optional[float] = None


class ContenidoDetalle(ContenidoResponse):
    """Contenido con información completa"""
    total_palabras: int = 0
    tiempo_lectura_estimado: int = 0  # minutos
    actividades: List["ActividadResumen"] = []


# ========================================
# ACTIVIDAD
# ========================================
class ActividadBase(BaseModel):
    tipo: str = Field(..., 
        regex="^(sopa_letras|completar_palabras|preguntas|secuencia|verdadero_falso|emparejamiento|multiple_choice|ordenar_oraciones)$"
    )
    titulo: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = None
    puntos_maximos: int = Field(..., gt=0)
    tiempo_estimado: Optional[int] = None  # minutos
    dificultad: Optional[int] = Field(None, ge=1, le=3)


class ActividadCreate(ActividadBase):
    contenido_id: int
    configuracion: Dict[str, Any]


class ActividadUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    configuracion: Optional[Dict[str, Any]] = None
    puntos_maximos: Optional[int] = Field(None, gt=0)
    tiempo_estimado: Optional[int] = None
    dificultad: Optional[int] = Field(None, ge=1, le=3)
    activo: Optional[bool] = None


class ActividadResponse(ActividadBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    contenido_id: int
    configuracion: Dict[str, Any]
    activo: bool
    fecha_creacion: datetime


class ActividadResumen(BaseModel):
    """Resumen de actividad para listados"""
    id: int
    tipo: str
    titulo: str
    puntos_maximos: int
    dificultad: Optional[int] = None
    completada: bool = False


# ========================================
# PREGUNTA
# ========================================
class PreguntaBase(BaseModel):
    texto_pregunta: str = Field(..., min_length=1)
    tipo_respuesta: str = Field(..., 
        regex="^(multiple_choice|verdadero_falso|texto_libre|emparejamiento)$"
    )
    puntuacion: int = Field(..., gt=0)
    explicacion: Optional[str] = None
    orden: int = Field(default=1, ge=1)


class PreguntaCreate(PreguntaBase):
    actividad_id: int
    opciones: Optional[Dict[str, Any]] = None
    respuesta_correcta: str


class PreguntaUpdate(BaseModel):
    texto_pregunta: Optional[str] = Field(None, min_length=1)
    opciones: Optional[Dict[str, Any]] = None
    respuesta_correcta: Optional[str] = None
    puntuacion: Optional[int] = Field(None, gt=0)
    explicacion: Optional[str] = None
    orden: Optional[int] = Field(None, ge=1)


class PreguntaResponse(PreguntaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    actividad_id: int
    opciones: Optional[Dict[str, Any]] = None
    # La respuesta correcta NO se envía al frontend hasta después de responder


class PreguntaConRespuesta(PreguntaResponse):
    """Pregunta con la respuesta correcta (solo para corrección)"""
    respuesta_correcta: str


# ========================================
# PROGRESO ACTIVIDAD
# ========================================
class ResponderActividadRequest(BaseModel):
    estudiante_id: int
    respuestas: Dict[str, Any]  # {pregunta_id: respuesta}
    tiempo_completacion: Optional[int] = None  # segundos


class ProgresoActividadResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    actividad_id: int
    puntuacion: float
    fecha_completacion: datetime
    intentos: int
    tiempo_completacion: Optional[int] = None
    errores_cometidos: int
    
    # Información adicional
    puntuacion_maxima: int
    porcentaje: float
    aprobado: bool


class ResultadoActividad(BaseModel):
    """Resultado detallado al completar una actividad"""
    progreso: ProgresoActividadResponse
    respuestas_correctas: int
    respuestas_incorrectas: int
    puntos_obtenidos: int
    puntos_maximos: int
    porcentaje: float
    aprobado: bool
    tiempo_usado: Optional[int] = None
    mensaje: str
    detalles_respuestas: List[Dict[str, Any]]