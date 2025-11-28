from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime


# ========================================
# EJERCICIO PRÁCTICA
# ========================================
class EjercicioPracticaBase(BaseModel):
    tipo_ejercicio: str = Field(..., 
        regex="^(palabras_aisladas|oraciones|ritmo|entonacion|puntuacion)$"
    )
    palabras_objetivo: List[str]
    texto_practica: str
    dificultad: Optional[int] = Field(None, ge=1, le=3)


class EjercicioPracticaCreate(EjercicioPracticaBase):
    estudiante_id: int
    evaluacion_id: int


class EjercicioPracticaUpdate(BaseModel):
    completado: Optional[bool] = None
    intentos: Optional[int] = None


class EjercicioPracticaResponse(EjercicioPracticaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    evaluacion_id: int
    completado: bool
    intentos: int
    fecha_creacion: datetime
    fecha_completacion: Optional[datetime] = None


class EjercicioConResultados(EjercicioPracticaResponse):
    """Ejercicio con historial de resultados"""
    resultados: List["ResultadoEjercicioResponse"]
    mejor_puntuacion: Optional[float] = None
    ultima_puntuacion: Optional[float] = None
    mejora_porcentual: Optional[float] = None


# ========================================
# FRAGMENTO PRÁCTICA
# ========================================
class FragmentoPracticaBase(BaseModel):
    texto_fragmento: str
    posicion_inicio: int
    posicion_fin: int
    tipo_error_asociado: Optional[str] = None


class FragmentoPracticaCreate(FragmentoPracticaBase):
    ejercicio_id: int


class FragmentoPracticaResponse(FragmentoPracticaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    ejercicio_id: int
    completado: bool
    mejora_lograda: bool


# ========================================
# RESULTADO EJERCICIO
# ========================================
class ResultadoEjercicioCreate(BaseModel):
    ejercicio_id: int
    audio_url: Optional[str] = None
    tiempo_practica: Optional[int] = None  # segundos


class ResultadoEjercicioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    ejercicio_id: int
    puntuacion: Optional[float] = None
    audio_url: Optional[str] = None
    retroalimentacion_ia: Optional[str] = None
    errores_corregidos: int
    tiempo_practica: Optional[int] = None
    fecha_completacion: datetime


class CompletarEjercicioRequest(BaseModel):
    """Request para completar un ejercicio de práctica"""
    ejercicio_id: int
    audio_file: Optional[str] = None  # URL del audio grabado
    tiempo_practica: int  # segundos


class CompletarEjercicioResponse(BaseModel):
    """Response al completar ejercicio"""
    resultado: ResultadoEjercicioResponse
    ejercicio_completado: bool
    puntuacion_obtenida: float
    mejora_lograda: bool
    mensaje: str
    puede_continuar: bool  # Si puede volver a la lectura completa