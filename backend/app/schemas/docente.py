from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, List
from datetime import datetime, date


# ========================================
# RECOMPENSA
# ========================================
class RecompensaBase(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=200)
    descripcion: Optional[str] = None
    tipo: str = Field(..., regex="^(insignia|puntos|desbloqueo|avatar|trofeo)$")
    puntos_requeridos: Optional[int] = None
    nivel_requerido: Optional[int] = None
    rareza: str = Field(default="comun", regex="^(comun|raro|epico|legendario)$")


class RecompensaCreate(RecompensaBase):
    lectura_id: Optional[int] = None
    imagen_url: Optional[str] = None


class RecompensaUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=200)
    descripcion: Optional[str] = None
    puntos_requeridos: Optional[int] = None
    nivel_requerido: Optional[int] = None
    imagen_url: Optional[str] = None
    rareza: Optional[str] = Field(None, regex="^(comun|raro|epico|legendario)$")
    activo: Optional[bool] = None


class RecompensaResponse(RecompensaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    lectura_id: Optional[int] = None
    imagen_url: Optional[str] = None
    activo: bool
    fecha_creacion: datetime


class RecompensaEstudianteResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    recompensa_id: int
    fecha_obtencion: datetime
    visto: bool
    
    # Datos de la recompensa
    recompensa: RecompensaResponse


class OtorgarRecompensaRequest(BaseModel):
    estudiante_id: int
    recompensa_id: int


# ========================================
# MISIÓN DIARIA
# ========================================
class MisionDiariaBase(BaseModel):
    tipo_mision: str
    objetivo: int
    recompensa_puntos: int = 50


class MisionDiariaCreate(MisionDiariaBase):
    estudiante_id: int


class MisionDiariaUpdate(BaseModel):
    progreso: Optional[int] = None
    completada: Optional[bool] = None


class MisionDiariaResponse(MisionDiariaBase):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    progreso: int
    completada: bool
    fecha: date
    
    # Cálculos
    porcentaje_completado: float = 0.0


class MisionesDiariasEstudiante(BaseModel):
    """Todas las misiones del día de un estudiante"""
    estudiante_id: int
    fecha: date
    misiones: List[MisionDiariaResponse]
    total_misiones: int
    completadas: int
    puntos_disponibles: int
    puntos_obtenidos: int


# ========================================
# HISTORIAL PUNTOS
# ========================================
class HistorialPuntosCreate(BaseModel):
    estudiante_id: int
    motivo: str
    puntos: int


class HistorialPuntosResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    estudiante_id: int
    motivo: str
    puntos: int
    fecha: datetime


# ========================================
# TABLERO DE LÍDERES
# ========================================
class LiderItem(BaseModel):
    """Item del tablero de líderes"""
    posicion: int
    estudiante_id: int
    nombre_completo: str
    avatar_url: Optional[str] = None
    nivel_actual: int
    puntos_totales: int
    lecturas_completadas: int
    racha_actual: int
    
    # Indicador si es el usuario actual
    es_actual: bool = False


class TableroDeLideres(BaseModel):
    """Tablero de líderes completo"""
    tipo: str = "global"  # global, curso, nivel
    fecha_actualizacion: datetime
    lideres: List[LiderItem]
    total_participantes: int
    posicion_usuario: Optional[int] = None


# ========================================
# ESTADÍSTICAS GAMIFICACIÓN
# ========================================
class EstadisticasGamificacion(BaseModel):
    """Estadísticas completas de gamificación de un estudiante"""
    estudiante_id: int
    
    # Nivel y puntos
    nivel_actual: int
    puntos_totales: int
    puntos_nivel_actual: int
    puntos_siguiente_nivel: int
    porcentaje_nivel: float
    
    # Actividad
    lecturas_completadas: int
    actividades_completadas: int
    ejercicios_completados: int
    
    # Rachas
    racha_actual: int
    racha_maxima: int
    dias_consecutivos: int
    
    # Recompensas
    total_recompensas: int
    insignias: int
    trofeos: int
    recompensas_nuevas: int  # No vistas
    
    # Misiones
    misiones_hoy: int
    misiones_completadas_hoy: int
    
    # Comparativa
    posicion_ranking: Optional[int] = None
    percentil: Optional[float] = None  # Top X%


class ResumenProgreso(BaseModel):
    """Resumen del progreso para mostrar al estudiante"""
    estudiante_id: int
    nombre_completo: str
    
    # Progreso general
    nivel: int
    puntos: int
    porcentaje_nivel: float
    
    # Última actividad
    ultima_lectura: Optional[datetime] = None
    ultima_actividad: Optional[datetime] = None
    dias_sin_actividad: int
    
    # Logros recientes
    recompensas_recientes: List[RecompensaResponse]
    misiones_pendientes: List[MisionDiariaResponse]
    
    # Próximo objetivo
    proximo_nivel: int
    puntos_faltantes: int
    proxima_recompensa: Optional[RecompensaResponse] = None