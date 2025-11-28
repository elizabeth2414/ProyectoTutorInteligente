from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


class FaseLectura(str, Enum):
    ESCUCHANDO = "escuchando"
    LEYENDO = "leyendo"
    PRACTICANDO = "practicando"
    COMPLETADO = "completado"


class TipoError(str, Enum):
    SUSTITUCION = "sustitucion"
    OMISION = "omision"
    INSERCION = "insercion"
    PUNTUACION = "puntuacion"
    ENTONACION = "entonacion"
    VELOCIDAD = "velocidad"
    FLUIDEZ = "fluidez"


# ========================================
# SESIÓN DE LECTURA
# ========================================
class SesionLecturaCreate(BaseModel):
    estudiante_id: int
    contenido_id: int


class SesionLecturaUpdate(BaseModel):
    fase: Optional[FaseLectura] = None
    audio_referencia_escuchado: Optional[bool] = None
    ejercicios_pendientes: Optional[int] = None


class SesionLecturaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    contenido_id: int
    fase: str
    audio_referencia_escuchado: bool
    intentos_lectura: int
    ejercicios_pendientes: int
    fecha_inicio: datetime
    fecha_completacion: Optional[datetime] = None
    tiempo_total_sesion: Optional[int] = None


# ========================================
# EVALUACIÓN DE LECTURA
# ========================================
class EvaluacionCreate(BaseModel):
    estudiante_id: int
    contenido_id: int
    audio_file: str  # URL del audio subido


class EvaluacionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    contenido_id: int
    fecha_evaluacion: datetime
    puntuacion_pronunciacion: Optional[float] = None
    velocidad_lectura: Optional[float] = None
    fluidez: Optional[float] = None
    precision_palabras: Optional[float] = None
    retroalimentacion_ia: Optional[str] = None
    audio_url: Optional[str] = None
    duracion_audio: Optional[int] = None
    estado: str


# ========================================
# ANÁLISIS DE IA
# ========================================
class PalabraDetectada(BaseModel):
    palabra: str
    confianza: float
    timestamp_inicio: float
    timestamp_fin: float
    precision: float


class ErroresResumen(BaseModel):
    sustitucion: int = 0
    omision: int = 0
    insercion: int = 0
    puntuacion: int = 0
    entonacion: int = 0
    velocidad: int = 0
    fluidez: int = 0


class Pausa(BaseModel):
    posicion: int
    duracion: float


class AnalisisIAResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    evaluacion_id: int
    modelo_usado: str
    precision_global: float
    palabras_detectadas: List[Dict[str, Any]]
    errores_detectados: Dict[str, int]
    tiempo_procesamiento: float
    fecha_analisis: datetime
    palabras_por_minuto: Optional[float] = None
    pausas_detectadas: Optional[List[Dict[str, Any]]] = None
    entonacion_score: Optional[float] = None
    ritmo_score: Optional[float] = None


# ========================================
# DETALLE DE EVALUACIÓN (POR PALABRA)
# ========================================
class DetalleEvaluacionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    palabra: str
    posicion_en_texto: int
    precision_pronunciacion: Optional[float] = None
    retroalimentacion_palabra: Optional[str] = None
    timestamp_inicio: Optional[float] = None
    timestamp_fin: Optional[float] = None
    tipo_tokenizacion: Optional[str] = None
    errores: List["ErrorPronunciacionResponse"] = []


# ========================================
# ERROR DE PRONUNCIACIÓN
# ========================================
class ErrorPronunciacionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    tipo_error: str
    palabra_original: Optional[str] = None
    palabra_detectada: Optional[str] = None
    timestamp_inicio: Optional[float] = None
    timestamp_fin: Optional[float] = None
    severidad: Optional[int] = None
    sugerencia_correccion: Optional[str] = None


# ========================================
# INTENTO DE LECTURA
# ========================================
class IntentoLecturaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    numero_intento: int
    puntuacion_pronunciacion: Optional[float] = None
    velocidad_lectura: Optional[float] = None
    fluidez: Optional[float] = None
    audio_url: Optional[str] = None
    fecha_intento: datetime


# ========================================
# RESPUESTA COMPLETA DE EVALUACIÓN
# ========================================
class EvaluacionCompleta(BaseModel):
    evaluacion: EvaluacionResponse
    analisis: Optional[AnalisisIAResponse] = None
    detalles: List[DetalleEvaluacionResponse] = []
    intentos: List[IntentoLecturaResponse] = []
    
    # Métricas adicionales calculadas
    mejora_respecto_anterior: Optional[float] = None
    areas_mejorar: List[str] = []
    palabras_practicar: List[str] = []
    siguiente_accion: str  # "practicar", "repetir", "completado"


# ========================================
# REQUEST PARA ANÁLISIS
# ========================================
class AudioAnalysisRequest(BaseModel):
    audio_url: str
    contenido_texto: str
    estudiante_id: int
    contenido_id: int
    sesion_id: Optional[int] = None


class AudioAnalysisResponse(BaseModel):
    evaluacion_id: int
    puntuacion_general: float
    retroalimentacion: str
    errores_principales: List[Dict[str, Any]]
    palabras_practicar: List[str]
    debe_practicar: bool
    puede_continuar: bool
    mensaje_motivacional: str