from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from loguru import logger
import os
import uuid
from datetime import datetime

from app.database import get_db
from app.schemas.evaluacion import (
    AudioAnalysisRequest,
    AudioAnalysisResponse,
    EvaluacionCompleta,
    EvaluacionResponse,
    SesionLecturaCreate,
    SesionLecturaResponse,
    SesionLecturaUpdate
)
from app.models.evaluacion import (
    EvaluacionLectura,
    AnalisisIA,
    DetalleEvaluacion,
    ErrorPronunciacion,
    IntentoLectura,
    SesionLectura
)
from app.models.estudiante import Estudiante
from app.models.contenido import ContenidoLectura
from app.services.speech_service import speech_service
from app.services.storage_service import storage_service
from app.services.evaluation_service import evaluation_service
from app.api.deps import get_current_user
from app.core.config import settings

router = APIRouter()


@router.post("/sesion/iniciar", response_model=SesionLecturaResponse)
async def iniciar_sesion_lectura(
    sesion_data: SesionLecturaCreate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Iniciar una nueva sesión de lectura para un estudiante
    
    Flujo:
    1. Estudiante inicia sesión -> fase: 'escuchando'
    2. Escucha el audio de referencia
    3. Empieza a leer -> fase: 'leyendo'
    4. Si hay errores -> fase: 'practicando'
    5. Cuando mejora -> fase: 'completado'
    """
    try:
        # Verificar que el contenido existe
        result = await db.execute(
            select(ContenidoLectura).where(ContenidoLectura.id == sesion_data.contenido_id)
        )
        contenido = result.scalar_one_or_none()
        if not contenido:
            raise HTTPException(status_code=404, detail="Contenido no encontrado")
        
        # Verificar que el estudiante existe
        result = await db.execute(
            select(Estudiante).where(Estudiante.id == sesion_data.estudiante_id)
        )
        estudiante = result.scalar_one_or_none()
        if not estudiante:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        
        # Crear sesión
        sesion = SesionLectura(
            estudiante_id=sesion_data.estudiante_id,
            contenido_id=sesion_data.contenido_id,
            fase="escuchando"
        )
        
        db.add(sesion)
        await db.commit()
        await db.refresh(sesion)
        
        logger.info(f"📖 Nueva sesión de lectura iniciada - ID: {sesion.id}")
        return sesion
        
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error al iniciar sesión: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.patch("/sesion/{sesion_id}", response_model=SesionLecturaResponse)
async def actualizar_sesion(
    sesion_id: int,
    update_data: SesionLecturaUpdate,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Actualizar el estado de una sesión de lectura
    """
    result = await db.execute(
        select(SesionLectura).where(SesionLectura.id == sesion_id)
    )
    sesion = result.scalar_one_or_none()
    
    if not sesion:
        raise HTTPException(status_code=404, detail="Sesión no encontrada")
    
    # Actualizar campos
    if update_data.fase:
        sesion.fase = update_data.fase
    if update_data.audio_referencia_escuchado is not None:
        sesion.audio_referencia_escuchado = update_data.audio_referencia_escuchado
    if update_data.ejercicios_pendientes is not None:
        sesion.ejercicios_pendientes = update_data.ejercicios_pendientes
    
    # Si se completa, marcar fecha
    if update_data.fase == "completado":
        sesion.fecha_completacion = datetime.utcnow()
        tiempo_total = (datetime.utcnow() - sesion.fecha_inicio).total_seconds()
        sesion.tiempo_total_sesion = int(tiempo_total)
    
    await db.commit()
    await db.refresh(sesion)
    
    return sesion


@router.post("/analizar-audio", response_model=AudioAnalysisResponse)
async def analizar_audio_estudiante(
    audio: UploadFile = File(...),
    estudiante_id: int = Form(...),
    contenido_id: int = Form(...),
    sesion_id: int = Form(None),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Analizar el audio de lectura de un estudiante
    
    Este es el endpoint principal que:
    1. Recibe el audio del estudiante
    2. Lo transcribe usando IA (Vosk/Whisper)
    3. Compara con el texto original
    4. Detecta errores de pronunciación
    5. Genera retroalimentación
    6. Crea ejercicios de práctica si es necesario
    """
    try:
        logger.info(f"🎤 Analizando audio - Estudiante: {estudiante_id}, Contenido: {contenido_id}")
        
        # Verificar contenido
        result = await db.execute(
            select(ContenidoLectura).where(ContenidoLectura.id == contenido_id)
        )
        contenido = result.scalar_one_or_none()
        if not contenido:
            raise HTTPException(status_code=404, detail="Contenido no encontrado")
        
        # Guardar audio
        file_extension = os.path.splitext(audio.filename)[1]
        unique_filename = f"{uuid.uuid4()}{file_extension}"
        audio_path = os.path.join(settings.UPLOAD_DIR, "audios", unique_filename)
        
        os.makedirs(os.path.dirname(audio_path), exist_ok=True)
        
        with open(audio_path, "wb") as f:
            content = await audio.read()
            f.write(content)
        
        logger.info(f"💾 Audio guardado: {audio_path}")
        
        # Analizar pronunciación con IA
        analisis_resultado = await speech_service.analyze_pronunciation(
            audio_path=audio_path,
            texto_original=contenido.contenido,
            estudiante_id=estudiante_id
        )
        
        # Crear registro de evaluación
        evaluacion = EvaluacionLectura(
            estudiante_id=estudiante_id,
            contenido_id=contenido_id,
            puntuacion_pronunciacion=analisis_resultado["puntuaciones"]["puntuacion_pronunciacion"],
            velocidad_lectura=analisis_resultado["puntuaciones"]["velocidad_lectura"],
            fluidez=analisis_resultado["puntuaciones"]["fluidez"],
            precision_palabras=analisis_resultado["puntuaciones"]["precision_palabras"],
            retroalimentacion_ia=analisis_resultado["retroalimentacion"],
            audio_url=unique_filename,
            duracion_audio=int(analisis_resultado["caracteristicas_audio"]["duracion_segundos"]),
            estado="completado"
        )
        
        db.add(evaluacion)
        await db.flush()  # Para obtener el ID
        
        # Guardar análisis de IA
        analisis_ia = AnalisisIA(
            evaluacion_id=evaluacion.id,
            modelo_usado=analisis_resultado["modelo_usado"],
            precision_global=analisis_resultado["puntuaciones"]["precision_palabras"],
            palabras_detectadas=analisis_resultado.get("caracteristicas_audio", {}),
            errores_detectados={
                error["tipo"]: 1 for error in analisis_resultado["errores_detalle"]
            },
            tiempo_procesamiento=1.0,  # Placeholder
            palabras_por_minuto=analisis_resultado["puntuaciones"]["velocidad_lectura"],
            entonacion_score=analisis_resultado["puntuaciones"].get("entonacion_score", 0),
            ritmo_score=analisis_resultado["puntuaciones"].get("fluidez", 0)
        )
        
        db.add(analisis_ia)
        
        # Guardar detalles por palabra
        for error in analisis_resultado["errores_detalle"]:
            detalle = DetalleEvaluacion(
                evaluacion_id=evaluacion.id,
                palabra=error.get("palabra_original", ""),
                posicion_en_texto=error.get("posicion", 0),
                precision_pronunciacion=70.0 if error["tipo"] == "sustitucion" else 0.0
            )
            db.add(detalle)
            await db.flush()
            
            # Crear error de pronunciación
            error_pron = ErrorPronunciacion(
                detalle_evaluacion_id=detalle.id,
                tipo_error=error["tipo"],
                palabra_original=error.get("palabra_original", ""),
                palabra_detectada=error.get("palabra_detectada", ""),
                severidad=error.get("severidad", 3)
            )
            db.add(error_pron)
        
        # Actualizar sesión si existe
        if sesion_id:
            result = await db.execute(
                select(SesionLectura).where(SesionLectura.id == sesion_id)
            )
            sesion = result.scalar_one_or_none()
            if sesion:
                sesion.intentos_lectura += 1
                
                # Si debe practicar, cambiar fase
                if analisis_resultado["debe_practicar"]:
                    sesion.fase = "practicando"
                    sesion.ejercicios_pendientes = len(analisis_resultado["palabras_practicar"])
                else:
                    sesion.fase = "completado"
                    sesion.fecha_completacion = datetime.utcnow()
        
        await db.commit()
        await db.refresh(evaluacion)
        
        # Generar ejercicios de práctica si es necesario
        if analisis_resultado["debe_practicar"]:
            await evaluation_service.create_practice_exercises(
                db=db,
                estudiante_id=estudiante_id,
                evaluacion_id=evaluacion.id,
                palabras_practicar=analisis_resultado["palabras_practicar"],
                texto_original=contenido.contenido
            )
        
        logger.info(f"✅ Análisis completado - Evaluación ID: {evaluacion.id}")
        
        # Mensaje motivacional
        puntuacion = analisis_resultado["puntuaciones"]["puntuacion_pronunciacion"]
        if puntuacion >= 90:
            mensaje = "¡Increíble! ¡Lo hiciste excelente! 🌟"
        elif puntuacion >= 75:
            mensaje = "¡Muy bien! Sigue así 👍"
        elif puntuacion >= 60:
            mensaje = "¡Buen trabajo! Practiquemos un poco más 💪"
        else:
            mensaje = "¡Vamos! Con práctica mejorarás mucho 🚀"
        
        return AudioAnalysisResponse(
            evaluacion_id=evaluacion.id,
            puntuacion_general=puntuacion,
            retroalimentacion=analisis_resultado["retroalimentacion"],
            errores_principales=[
                {
                    "tipo": error["tipo"],
                    "palabra": error.get("palabra_original", ""),
                    "severidad": error.get("severidad", 3)
                }
                for error in analisis_resultado["errores_detalle"][:5]
            ],
            palabras_practicar=analisis_resultado["palabras_practicar"],
            debe_practicar=analisis_resultado["debe_practicar"],
            puede_continuar=not analisis_resultado["debe_practicar"],
            mensaje_motivacional=mensaje
        )
        
    except Exception as e:
        await db.rollback()
        logger.error(f"❌ Error al analizar audio: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error al analizar audio: {str(e)}")


@router.get("/estudiante/{estudiante_id}", response_model=List[EvaluacionResponse])
async def get_evaluaciones_estudiante(
    estudiante_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Obtener todas las evaluaciones de un estudiante
    """
    result = await db.execute(
        select(EvaluacionLectura)
        .where(EvaluacionLectura.estudiante_id == estudiante_id)
        .order_by(EvaluacionLectura.fecha_evaluacion.desc())
    )
    evaluaciones = result.scalars().all()
    
    return evaluaciones


@router.get("/{evaluacion_id}/detalle", response_model=EvaluacionCompleta)
async def get_evaluacion_detalle(
    evaluacion_id: int,
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_user)
):
    """
    Obtener el detalle completo de una evaluación incluyendo:
    - Datos básicos de la evaluación
    - Análisis de IA
    - Errores por palabra
    - Intentos previos
    - Recomendaciones
    """
    result = await db.execute(
        select(EvaluacionLectura).where(EvaluacionLectura.id == evaluacion_id)
    )
    evaluacion = result.scalar_one_or_none()
    
    if not evaluacion:
        raise HTTPException(status_code=404, detail="Evaluación no encontrada")
    
    # Obtener análisis
    result = await db.execute(
        select(AnalisisIA).where(AnalisisIA.evaluacion_id == evaluacion_id)
    )
    analisis = result.scalar_one_or_none()
    
    # Obtener detalles
    result = await db.execute(
        select(DetalleEvaluacion).where(DetalleEvaluacion.evaluacion_id == evaluacion_id)
    )
    detalles = result.scalars().all()
    
    # Obtener intentos
    result = await db.execute(
        select(IntentoLectura)
        .where(IntentoLectura.evaluacion_id == evaluacion_id)
        .order_by(IntentoLectura.numero_intento)
    )
    intentos = result.scalars().all()
    
    # Calcular mejora respecto anterior (si existe)
    mejora = None
    if len(intentos) > 1:
        mejora = intentos[-1].puntuacion_pronunciacion - intentos[0].puntuacion_pronunciacion
    
    # Áreas a mejorar
    areas_mejorar = []
    if evaluacion.velocidad_lectura < 60:
        areas_mejorar.append("velocidad")
    if evaluacion.fluidez < 70:
        areas_mejorar.append("fluidez")
    if evaluacion.puntuacion_pronunciacion < 80:
        areas_mejorar.append("pronunciación")
    
    # Siguiente acción
    if evaluacion.puntuacion_pronunciacion >= settings.MIN_PRONUNCIATION_SCORE:
        siguiente_accion = "completado"
    else:
        siguiente_accion = "practicar"
    
    return EvaluacionCompleta(
        evaluacion=evaluacion,
        analisis=analisis,
        detalles=detalles,
        intentos=intentos,
        mejora_respecto_anterior=mejora,
        areas_mejorar=areas_mejorar,
        palabras_practicar=[d.palabra for d in detalles if d.precision_pronunciacion < 70],
        siguiente_accion=siguiente_accion
    )
@router.post("/upload-audio")
async def upload_audio(file: UploadFile = File(...)):
    content = await file.read()
    saved_path = storage_service.save_file(file.filename, content)
    return {"filename": file.filename, "path": saved_path}
