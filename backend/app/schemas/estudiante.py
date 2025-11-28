from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Dict, Any
from datetime import date, datetime


# ========================================
# ESTUDIANTE
# ========================================
class EstudianteBase(BaseModel):
    fecha_nacimiento: date
    nivel_educativo: int = Field(..., ge=1, le=6)
    necesidades_especiales: Optional[str] = None
    avatar_url: Optional[str] = None


class EstudianteCreate(EstudianteBase):
    nombre: str = Field(..., min_length=1, max_length=100)
    apellido: str = Field(..., min_length=1, max_length=100)
    email: Optional[str] = None  # Opcional, si el docente quiere crear credenciales
    password: Optional[str] = None
    docente_id: int


class EstudianteUpdate(BaseModel):
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    nivel_educativo: Optional[int] = Field(None, ge=1, le=6)
    necesidades_especiales: Optional[str] = None
    avatar_url: Optional[str] = None
    configuracion: Optional[Dict[str, Any]] = None


class EstudianteResponse(EstudianteBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    usuario_id: Optional[int] = None
    docente_id: int
    creado_en: datetime
    activo: bool
    
    # Datos del usuario (si existe)
    nombre: Optional[str] = None
    apellido: Optional[str] = None
    email: Optional[str] = None


class EstudianteConProgreso(EstudianteResponse):
    """Estudiante con información de progreso"""
    nivel_actual: Optional[int] = None
    puntos_totales: Optional[int] = None
    lecturas_completadas: Optional[int] = None
    actividades_completadas: Optional[int] = None
    racha_actual: Optional[int] = None


# ========================================
# NIVEL ESTUDIANTE
# ========================================
class NivelEstudianteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    nivel_actual: int
    puntos_totales: int
    puntos_nivel_actual: int
    puntos_para_siguiente_nivel: int
    lecturas_completadas: int
    actividades_completadas: int
    racha_actual: int
    racha_maxima: int
    fecha_actualizacion: datetime
    
    # Cálculos adicionales
    porcentaje_nivel: float = 0.0
    puntos_faltantes: int = 0


class ActualizarPuntosRequest(BaseModel):
    puntos: int = Field(..., gt=0)
    motivo: str


# ========================================
# CURSO
# ========================================
class CursoBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = None
    nivel: int = Field(..., ge=1, le=6)


class CursoCreate(CursoBase):
    docente_id: int


class CursoUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    nivel: Optional[int] = Field(None, ge=1, le=6)
    activo: Optional[bool] = None


class CursoResponse(CursoBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    docente_id: int
    codigo_acceso: Optional[str] = None
    fecha_creacion: datetime
    activo: bool
    
    # Estadísticas
    total_estudiantes: int = 0


# ========================================
# ESTADÍSTICAS
# ========================================
class EstadisticasEstudiante(BaseModel):
    """Estadísticas generales de un estudiante"""
    estudiante_id: int
    nombre_completo: str
    
    # Nivel y puntos
    nivel_actual: int
    puntos_totales: int
    
    # Actividad
    lecturas_completadas: int
    actividades_completadas: int
    ejercicios_completados: int
    
    # Evaluaciones
    evaluaciones_totales: int
    promedio_pronunciacion: float
    promedio_velocidad: float
    promedio_fluidez: float
    
    # Recompensas
    insignias_obtenidas: int
    racha_actual: int
    racha_maxima: int
    
    # Última actividad
    ultima_lectura: Optional[datetime] = None
    dias_sin_actividad: int = 0