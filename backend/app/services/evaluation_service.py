from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Dict
from loguru import logger

from app.models.ejercicio import EjercicioPractica, FragmentoPractica
from app.models.evaluacion import EvaluacionLectura
from app.models.estudiante import NivelEstudiante
from app.models.gamificacion import HistorialPuntos
from app.core.config import settings


class EvaluationService:
    """
    Servicio para gestionar evaluaciones y crear ejercicios de práctica
    """
    
    async def create_practice_exercises(
        self,
        db: AsyncSession,
        estudiante_id: int,
        evaluacion_id: int,
        palabras_practicar: List[str],
        texto_original: str
    ) -> List[EjercicioPractica]:
        """
        Crear ejercicios de práctica basados en los errores detectados
        
        Args:
            db: Sesión de base de datos
            estudiante_id: ID del estudiante
            evaluacion_id: ID de la evaluación
            palabras_practicar: Lista de palabras que necesitan práctica
            texto_original: Texto completo de la lectura
        
        Returns:
            Lista de ejercicios creados
        """
        logger.info(f"📝 Creando ejercicios de práctica para estudiante {estudiante_id}")
        
        ejercicios_creados = []
        
        # 1. Ejercicio de palabras aisladas (si hay 3 o más palabras)
        if len(palabras_practicar) >= 3:
            ejercicio_palabras = EjercicioPractica(
                estudiante_id=estudiante_id,
                evaluacion_id=evaluacion_id,
                tipo_ejercicio="palabras_aisladas",
                palabras_objetivo=palabras_practicar[:5],  # Max 5 palabras
                texto_practica=", ".join(palabras_practicar[:5]),
                dificultad=2
            )
            db.add(ejercicio_palabras)
            ejercicios_creados.append(ejercicio_palabras)
            
            # Crear fragmentos para cada palabra
            for i, palabra in enumerate(palabras_practicar[:5]):
                fragmento = FragmentoPractica(
                    ejercicio_id=ejercicio_palabras.id,
                    texto_fragmento=palabra,
                    posicion_inicio=i,
                    posicion_fin=i,
                    tipo_error_asociado="pronunciacion"
                )
                db.add(fragmento)
        
        # 2. Ejercicio de oraciones (extraer oraciones con las palabras problema)
        oraciones_con_problemas = self._extract_sentences_with_words(
            texto_original, 
            palabras_practicar
        )
        
        if oraciones_con_problemas:
            ejercicio_oraciones = EjercicioPractica(
                estudiante_id=estudiante_id,
                evaluacion_id=evaluacion_id,
                tipo_ejercicio="oraciones",
                palabras_objetivo=palabras_practicar,
                texto_practica=". ".join(oraciones_con_problemas[:3]),
                dificultad=3
            )
            db.add(ejercicio_oraciones)
            ejercicios_creados.append(ejercicio_oraciones)
        
        await db.flush()
        
        logger.info(f"✅ {len(ejercicios_creados)} ejercicios creados")
        return ejercicios_creados
    
    def _extract_sentences_with_words(
        self, 
        texto: str, 
        palabras: List[str]
    ) -> List[str]:
        """
        Extraer oraciones que contienen las palabras problemáticas
        """
        import re
        
        # Dividir en oraciones
        oraciones = re.split(r'[.!?]+', texto)
        oraciones_filtradas = []
        
        for oracion in oraciones:
            oracion = oracion.strip()
            if not oracion:
                continue
            
            # Verificar si la oración contiene alguna palabra problemática
            oracion_lower = oracion.lower()
            for palabra in palabras:
                if palabra.lower() in oracion_lower:
                    oraciones_filtradas.append(oracion)
                    break
        
        return oraciones_filtradas
    
    async def evaluate_exercise_completion(
        self,
        db: AsyncSession,
        ejercicio_id: int,
        puntuacion: float
    ) -> Dict:
        """
        Evaluar si un ejercicio está completado satisfactoriamente
        
        Args:
            db: Sesión de base de datos
            ejercicio_id: ID del ejercicio
            puntuacion: Puntuación obtenida
        
        Returns:
            Dict con resultado de la evaluación
        """
        result = await db.execute(
            select(EjercicioPractica).where(EjercicioPractica.id == ejercicio_id)
        )
        ejercicio = result.scalar_one_or_none()
        
        if not ejercicio:
            raise ValueError("Ejercicio no encontrado")
        
        # Verificar si alcanzó el mínimo requerido
        mejora_lograda = puntuacion >= settings.MIN_PRONUNCIATION_SCORE
        
        # Actualizar ejercicio
        ejercicio.intentos += 1
        
        if mejora_lograda:
            ejercicio.completado = True
            ejercicio.fecha_completacion = func.now()
        
        await db.commit()
        
        return {
            "ejercicio_completado": mejora_lograda,
            "puntuacion": puntuacion,
            "intentos": ejercicio.intentos,
            "puede_continuar": mejora_lograda,
            "mensaje": self._get_feedback_message(puntuacion, ejercicio.intentos)
        }
    
    def _get_feedback_message(self, puntuacion: float, intentos: int) -> str:
        """
        Generar mensaje de retroalimentación
        """
        if puntuacion >= 90:
            return f"¡Excelente! Lo hiciste perfecto en el intento {intentos} 🌟"
        elif puntuacion >= settings.MIN_PRONUNCIATION_SCORE:
            return f"¡Muy bien! Has mejorado mucho 👍"
        elif intentos >= settings.MAX_PRACTICE_ITERATIONS:
            return "Has practicado bastante. Vamos a intentar con el texto completo de nuevo 💪"
        else:
            return f"Sigue practicando. Intento {intentos} de {settings.MAX_PRACTICE_ITERATIONS} 🚀"
    
    async def award_points_for_evaluation(
        self,
        db: AsyncSession,
        estudiante_id: int,
        puntuacion: float,
        primera_vez: bool = False
    ):
        """
        Otorgar puntos al estudiante por completar una evaluación
        """
        puntos_base = settings.POINTS_PER_READING
        
        # Bonificación por puntuación
        if puntuacion >= 95:
            puntos_bonus = settings.POINTS_PER_PERFECT_PRONUNCIATION
            motivo = f"Lectura perfecta ({puntuacion:.0f}%) 🌟"
        elif puntuacion >= 90:
            puntos_bonus = 150
            motivo = f"Excelente lectura ({puntuacion:.0f}%) ⭐"
        elif puntuacion >= 80:
            puntos_bonus = 100
            motivo = f"Muy buena lectura ({puntuacion:.0f}%) ✨"
        elif puntuacion >= 70:
            puntos_bonus = 50
            motivo = f"Buena lectura ({puntuacion:.0f}%) 👍"
        else:
            puntos_bonus = 0
            motivo = f"Lectura completada ({puntuacion:.0f}%)"
        
        # Bonificación por primera vez
        if primera_vez:
            puntos_bonus += 50
            motivo += " - ¡Primera lectura!"
        
        total_puntos = puntos_base + puntos_bonus
        
        # Registrar en historial
        historial = HistorialPuntos(
            estudiante_id=estudiante_id,
            motivo=motivo,
            puntos=total_puntos
        )
        db.add(historial)
        
        # Actualizar nivel del estudiante
        result = await db.execute(
            select(NivelEstudiante).where(NivelEstudiante.estudiante_id == estudiante_id)
        )
        nivel = result.scalar_one_or_none()
        
        if nivel:
            nivel.puntos_totales += total_puntos
            nivel.puntos_nivel_actual += total_puntos
            nivel.lecturas_completadas += 1
            
            # Verificar si subió de nivel
            while nivel.puntos_nivel_actual >= nivel.puntos_para_siguiente_nivel:
                nivel.puntos_nivel_actual -= nivel.puntos_para_siguiente_nivel
                nivel.nivel_actual += 1
                nivel.puntos_para_siguiente_nivel = self._calculate_next_level_points(
                    nivel.nivel_actual
                )
                
                logger.info(f"🎉 ¡Estudiante {estudiante_id} subió al nivel {nivel.nivel_actual}!")
        
        await db.commit()
        
        return {
            "puntos_otorgados": total_puntos,
            "puntos_base": puntos_base,
            "puntos_bonus": puntos_bonus,
            "motivo": motivo,
            "nuevo_nivel": nivel.nivel_actual if nivel else None
        }
    
    def _calculate_next_level_points(self, nivel_actual: int) -> int:
        """
        Calcular puntos necesarios para el siguiente nivel
        Fórmula: 1000 * (1.5 ^ (nivel - 1))
        """
        return int(1000 * (1.5 ** (nivel_actual - 1)))
    
    async def get_student_statistics(
        self,
        db: AsyncSession,
        estudiante_id: int
    ) -> Dict:
        """
        Obtener estadísticas generales de un estudiante
        """
        # Total de evaluaciones
        result = await db.execute(
            select(func.count(EvaluacionLectura.id))
            .where(EvaluacionLectura.estudiante_id == estudiante_id)
        )
        total_evaluaciones = result.scalar()
        
        # Promedio de puntuaciones
        result = await db.execute(
            select(
                func.avg(EvaluacionLectura.puntuacion_pronunciacion),
                func.avg(EvaluacionLectura.velocidad_lectura),
                func.avg(EvaluacionLectura.fluidez)
            )
            .where(EvaluacionLectura.estudiante_id == estudiante_id)
        )
        promedios = result.first()
        
        # Nivel del estudiante
        result = await db.execute(
            select(NivelEstudiante).where(NivelEstudiante.estudiante_id == estudiante_id)
        )
        nivel = result.scalar_one_or_none()
        
        return {
            "total_evaluaciones": total_evaluaciones,
            "promedio_pronunciacion": float(promedios[0]) if promedios[0] else 0.0,
            "promedio_velocidad": float(promedios[1]) if promedios[1] else 0.0,
            "promedio_fluidez": float(promedios[2]) if promedios[2] else 0.0,
            "nivel_actual": nivel.nivel_actual if nivel else 1,
            "puntos_totales": nivel.puntos_totales if nivel else 0,
            "lecturas_completadas": nivel.lecturas_completadas if nivel else 0
        }


# Instancia global del servicio
evaluation_service = EvaluationService()