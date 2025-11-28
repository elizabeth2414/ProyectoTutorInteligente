import os
import wave
import json
import asyncio
from typing import Dict, List, Tuple, Optional
from pathlib import Path
import numpy as np
from loguru import logger

from app.core.config import settings


class SpeechAnalysisService:
    """
    Servicio para análisis de pronunciación usando múltiples modelos de IA
    """
    
    def __init__(self):
        self.vosk_model = None
        self.whisper_model = None
        self.wav2vec_model = None
        self.wav2vec_processor = None
        
        # Inicializar modelos según configuración
        if settings.USE_VOSK:
            self._init_vosk()
        if settings.USE_WHISPER:
            self._init_whisper()
        if settings.USE_WAV2VEC:
            self._init_wav2vec()
    
    def _init_vosk(self):
        """Inicializar modelo Vosk (offline)"""
        try:
            from vosk import Model
            model_path = settings.VOSK_MODEL_PATH
            if os.path.exists(model_path):
                self.vosk_model = Model(model_path)
                logger.info(f"✅ Modelo Vosk cargado desde {model_path}")
            else:
                logger.warning(f"⚠️ Modelo Vosk no encontrado en {model_path}")
                logger.info("Descarga el modelo desde: https://alphacephei.com/vosk/models")
        except Exception as e:
            logger.error(f"❌ Error al cargar Vosk: {e}")
    
    def _init_whisper(self):
        """Inicializar modelo Whisper"""
        try:
            import whisper
            self.whisper_model = whisper.load_model(settings.WHISPER_MODEL)
            logger.info(f"✅ Modelo Whisper '{settings.WHISPER_MODEL}' cargado")
        except Exception as e:
            logger.error(f"❌ Error al cargar Whisper: {e}")
    
    def _init_wav2vec(self):
        """Inicializar modelo Wav2Vec 2.0"""
        try:
            from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor
            self.wav2vec_processor = Wav2Vec2Processor.from_pretrained(settings.WAV2VEC_MODEL)
            self.wav2vec_model = Wav2Vec2ForCTC.from_pretrained(settings.WAV2VEC_MODEL)
            logger.info(f"✅ Modelo Wav2Vec cargado: {settings.WAV2VEC_MODEL}")
        except Exception as e:
            logger.error(f"❌ Error al cargar Wav2Vec: {e}")
    
    async def analyze_pronunciation(
        self,
        audio_path: str,
        texto_original: str,
        estudiante_id: int
    ) -> Dict:
        """
        Analizar pronunciación del audio comparándolo con el texto original
        
        Args:
            audio_path: Ruta al archivo de audio
            texto_original: Texto que debía leer el estudiante
            estudiante_id: ID del estudiante
        
        Returns:
            Dict con análisis completo de pronunciación
        """
        logger.info(f"🎤 Analizando pronunciación para estudiante {estudiante_id}")
        
        try:
            # 1. Transcribir audio a texto
            transcripcion = await self._transcribe_audio(audio_path)
            
            # 2. Analizar características del audio (velocidad, pausas, etc.)
            caracteristicas = await self._analyze_audio_features(audio_path)
            
            # 3. Comparar transcripción con texto original
            comparacion = self._compare_texts(texto_original, transcripcion)
            
            # 4. Detectar errores específicos por palabra
            errores_detalle = self._detect_word_errors(
                texto_original,
                transcripcion,
                caracteristicas
            )
            
            # 5. Calcular puntuaciones
            puntuaciones = self._calculate_scores(comparacion, caracteristicas, errores_detalle)
            
            # 6. Generar retroalimentación
            retroalimentacion = self._generate_feedback(
                puntuaciones,
                errores_detalle,
                caracteristicas
            )
            
            # 7. Identificar palabras para practicar
            palabras_practicar = self._identify_practice_words(errores_detalle)
            
            resultado = {
                "transcripcion": transcripcion,
                "caracteristicas_audio": caracteristicas,
                "comparacion": comparacion,
                "errores_detalle": errores_detalle,
                "puntuaciones": puntuaciones,
                "retroalimentacion": retroalimentacion,
                "palabras_practicar": palabras_practicar,
                "debe_practicar": puntuaciones["precision_palabras"] < settings.MIN_PRONUNCIATION_SCORE,
                "modelo_usado": self._get_active_model()
            }
            
            logger.info(f"✅ Análisis completado - Precisión: {puntuaciones['precision_palabras']:.2f}%")
            return resultado
            
        except Exception as e:
            logger.error(f"❌ Error en análisis de pronunciación: {e}")
            raise
    
    async def _transcribe_audio(self, audio_path: str) -> str:
        """Transcribir audio a texto usando el modelo configurado"""
        
        # Prioridad: Vosk > Whisper > Wav2Vec
        if settings.USE_VOSK and self.vosk_model:
            return await self._transcribe_with_vosk(audio_path)
        elif settings.USE_WHISPER and self.whisper_model:
            return await self._transcribe_with_whisper(audio_path)
        elif settings.USE_WAV2VEC and self.wav2vec_model:
            return await self._transcribe_with_wav2vec(audio_path)
        else:
            raise Exception("No hay modelo de transcripción disponible")
    
    async def _transcribe_with_vosk(self, audio_path: str) -> str:
        """Transcribir con Vosk"""
        from vosk import KaldiRecognizer
        import wave
        
        wf = wave.open(audio_path, "rb")
        rec = KaldiRecognizer(self.vosk_model, wf.getframerate())
        rec.SetWords(True)  # Para obtener timestamps de palabras
        
        transcripcion_completa = []
        palabras_con_tiempo = []
        
        while True:
            data = wf.readframes(4000)
            if len(data) == 0:
                break
            
            if rec.AcceptWaveform(data):
                result = json.loads(rec.Result())
                if "text" in result:
                    transcripcion_completa.append(result["text"])
                if "result" in result:
                    palabras_con_tiempo.extend(result["result"])
        
        # Resultado final
        result_final = json.loads(rec.FinalResult())
        if "text" in result_final:
            transcripcion_completa.append(result_final["text"])
        
        wf.close()
        
        # Guardar palabras con timestamps para análisis posterior
        self._word_timestamps = palabras_con_tiempo
        
        return " ".join(transcripcion_completa)
    
    async def _transcribe_with_whisper(self, audio_path: str) -> str:
        """Transcribir con Whisper"""
        result = self.whisper_model.transcribe(
            audio_path,
            language="es",
            word_timestamps=True
        )
        
        # Guardar timestamps
        if "segments" in result:
            self._word_timestamps = []
            for segment in result["segments"]:
                if "words" in segment:
                    self._word_timestamps.extend(segment["words"])
        
        return result["text"]
    
    async def _transcribe_with_wav2vec(self, audio_path: str) -> str:
        """Transcribir con Wav2Vec"""
        import torch
        import torchaudio
        
        # Cargar audio
        waveform, sample_rate = torchaudio.load(audio_path)
        
        # Resamplear si es necesario (Wav2Vec espera 16kHz)
        if sample_rate != 16000:
            resampler = torchaudio.transforms.Resample(sample_rate, 16000)
            waveform = resampler(waveform)
        
        # Procesar
        input_values = self.wav2vec_processor(
            waveform.squeeze().numpy(),
            sampling_rate=16000,
            return_tensors="pt"
        ).input_values
        
        # Predecir
        with torch.no_grad():
            logits = self.wav2vec_model(input_values).logits
        
        # Decodificar
        predicted_ids = torch.argmax(logits, dim=-1)
        transcription = self.wav2vec_processor.batch_decode(predicted_ids)[0]
        
        return transcription
    
    async def _analyze_audio_features(self, audio_path: str) -> Dict:
        """Analizar características del audio (velocidad, pausas, etc.)"""
        import librosa
        
        # Cargar audio
        y, sr = librosa.load(audio_path, sr=None)
        duracion = librosa.get_duration(y=y, sr=sr)
        
        # Detectar pausas (silencio > 0.5 segundos)
        pausas = self._detect_pauses(y, sr)
        
        # Analizar pitch (entonación) con Praat si está habilitado
        if settings.USE_PRAAT_ANALYSIS:
            analisis_praat = self._analyze_with_praat(audio_path)
        else:
            analisis_praat = {}
        
        # Calcular energía y RMS
        rms = librosa.feature.rms(y=y)[0]
        energia_promedio = np.mean(rms)
        
        return {
            "duracion_segundos": duracion,
            "pausas": pausas,
            "numero_pausas": len(pausas),
            "energia_promedio": float(energia_promedio),
            **analisis_praat
        }
    
    def _detect_pauses(self, y: np.ndarray, sr: int, umbral: float = 0.02) -> List[Dict]:
        """Detectar pausas en el audio"""
        import librosa
        
        # Calcular RMS frame por frame
        rms = librosa.feature.rms(y=y, frame_length=2048, hop_length=512)[0]
        
        # Detectar frames de silencio
        es_silencio = rms < umbral
        
        # Agrupar pausas consecutivas
        pausas = []
        inicio_pausa = None
        
        for i, silencio in enumerate(es_silencio):
            tiempo = librosa.frames_to_time(i, sr=sr, hop_length=512)
            
            if silencio and inicio_pausa is None:
                inicio_pausa = tiempo
            elif not silencio and inicio_pausa is not None:
                duracion = tiempo - inicio_pausa
                if duracion > 0.5:  # Solo pausas mayores a 0.5 segundos
                    pausas.append({
                        "inicio": inicio_pausa,
                        "fin": tiempo,
                        "duracion": duracion
                    })
                inicio_pausa = None
        
        return pausas
    
    def _analyze_with_praat(self, audio_path: str) -> Dict:
        """Análisis fonético con Praat"""
        try:
            import parselmouth
            
            sound = parselmouth.Sound(audio_path)
            
            # Extraer pitch (entonación)
            pitch = sound.to_pitch()
            pitch_values = pitch.selected_array['frequency']
            pitch_values = pitch_values[pitch_values != 0]  # Quitar valores sin pitch
            
            # Calcular intensidad
            intensity = sound.to_intensity()
            
            return {
                "pitch_promedio": float(np.mean(pitch_values)) if len(pitch_values) > 0 else 0,
                "pitch_std": float(np.std(pitch_values)) if len(pitch_values) > 0 else 0,
                "pitch_min": float(np.min(pitch_values)) if len(pitch_values) > 0 else 0,
                "pitch_max": float(np.max(pitch_values)) if len(pitch_values) > 0 else 0,
                "intensidad_promedio": float(intensity.get_average())
            }
        except Exception as e:
            logger.warning(f"⚠️ Error en análisis Praat: {e}")
            return {}
    
    def _compare_texts(self, texto_original: str, transcripcion: str) -> Dict:
        """Comparar texto original con transcripción"""
        from difflib import SequenceMatcher
        
        # Normalizar textos
        original_normalizado = self._normalize_text(texto_original)
        transcripcion_normalizada = self._normalize_text(transcripcion)
        
        # Palabras
        palabras_original = original_normalizado.split()
        palabras_transcripcion = transcripcion_normalizada.split()
        
        # Similitud general
        matcher = SequenceMatcher(None, original_normalizado, transcripcion_normalizada)
        similitud = matcher.ratio() * 100
        
        # Calcular errores
        total_palabras = len(palabras_original)
        palabras_correctas = sum(1 for p in palabras_transcripcion if p in palabras_original)
        precision = (palabras_correctas / total_palabras * 100) if total_palabras > 0 else 0
        
        return {
            "similitud_texto": similitud,
            "precision_palabras": precision,
            "total_palabras_original": total_palabras,
            "total_palabras_transcripcion": len(palabras_transcripcion),
            "palabras_correctas": palabras_correctas,
            "palabras_incorrectas": total_palabras - palabras_correctas
        }
    
    def _normalize_text(self, text: str) -> str:
        """Normalizar texto para comparación"""
        import re
        import unicodedata
        
        # Remover acentos
        text = ''.join(
            c for c in unicodedata.normalize('NFD', text)
            if unicodedata.category(c) != 'Mn'
        )
        
        # Minúsculas
        text = text.lower()
        
        # Remover puntuación
        text = re.sub(r'[^\w\s]', '', text)
        
        # Remover espacios múltiples
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _detect_word_errors(
        self,
        texto_original: str,
        transcripcion: str,
        caracteristicas: Dict
    ) -> List[Dict]:
        """Detectar errores específicos por palabra"""
        from difflib import SequenceMatcher
        
        palabras_original = texto_original.split()
        palabras_transcripcion = transcripcion.split()
        
        errores = []
        
        # Usar SequenceMatcher para alinear palabras
        matcher = SequenceMatcher(None, palabras_original, palabras_transcripcion)
        
        for tag, i1, i2, j1, j2 in matcher.get_opcodes():
            if tag == 'replace':
                # Sustitución
                for k in range(i2 - i1):
                    if i1 + k < len(palabras_original):
                        errores.append({
                            "tipo": "sustitucion",
                            "palabra_original": palabras_original[i1 + k],
                            "palabra_detectada": palabras_transcripcion[j1 + k] if j1 + k < len(palabras_transcripcion) else "",
                            "posicion": i1 + k,
                            "severidad": 3
                        })
            
            elif tag == 'delete':
                # Omisión
                for k in range(i2 - i1):
                    errores.append({
                        "tipo": "omision",
                        "palabra_original": palabras_original[i1 + k],
                        "palabra_detectada": "",
                        "posicion": i1 + k,
                        "severidad": 4
                    })
            
            elif tag == 'insert':
                # Inserción (palabra extra)
                for k in range(j2 - j1):
                    errores.append({
                        "tipo": "insercion",
                        "palabra_original": "",
                        "palabra_detectada": palabras_transcripcion[j1 + k],
                        "posicion": i1,
                        "severidad": 2
                    })
        
        return errores
    
    def _calculate_scores(
        self,
        comparacion: Dict,
        caracteristicas: Dict,
        errores: List[Dict]
    ) -> Dict:
        """Calcular puntuaciones finales"""
        
        # Puntuación de pronunciación (basada en precisión de palabras)
        puntuacion_pronunciacion = comparacion["precision_palabras"]
        
        # Velocidad de lectura (palabras por minuto)
        if caracteristicas["duracion_segundos"] > 0:
            palabras_por_minuto = (comparacion["total_palabras_original"] / caracteristicas["duracion_segundos"]) * 60
        else:
            palabras_por_minuto = 0
        
        # Fluidez (basada en pausas y continuidad)
        numero_pausas_esperadas = comparacion["total_palabras_original"] / 10  # Aprox 1 pausa cada 10 palabras
        exceso_pausas = max(0, caracteristicas["numero_pausas"] - numero_pausas_esperadas)
        fluidez = max(0, 100 - (exceso_pausas * 10))
        
        # Entonación y ritmo (si disponible de Praat)
        entonacion_score = caracteristicas.get("pitch_std", 0) / 100 * 100  # Normalizado
        entonacion_score = min(100, entonacion_score)
        
        return {
            "puntuacion_pronunciacion": round(puntuacion_pronunciacion, 2),
            "velocidad_lectura": round(palabras_por_minuto, 2),
            "fluidez": round(fluidez, 2),
            "precision_palabras": round(comparacion["precision_palabras"], 2),
            "entonacion_score": round(entonacion_score, 2)
        }
    
    def _generate_feedback(
        self,
        puntuaciones: Dict,
        errores: List[Dict],
        caracteristicas: Dict
    ) -> str:
        """Generar retroalimentación personalizada"""
        
        feedback = []
        
        # Evaluación general
        puntuacion = puntuaciones["puntuacion_pronunciacion"]
        if puntuacion >= 90:
            feedback.append("¡Excelente lectura! Tu pronunciación fue muy clara.")
        elif puntuacion >= 75:
            feedback.append("¡Muy bien! Tu pronunciación es buena, pero podemos mejorar.")
        elif puntuacion >= 60:
            feedback.append("Buen intento. Hay algunas áreas donde podemos mejorar.")
        else:
            feedback.append("Sigamos practicando juntos para mejorar tu lectura.")
        
        # Velocidad
        velocidad = puntuaciones["velocidad_lectura"]
        if velocidad < 60:
            feedback.append("Intenta leer un poco más rápido, pero sin apurarte.")
        elif velocidad > 150:
            feedback.append("Vas muy rápido. Intenta leer más despacio para pronunciar mejor.")
        
        # Pausas
        if caracteristicas["numero_pausas"] > 5:
            feedback.append("Intenta hacer menos pausas para que tu lectura sea más fluida.")
        
        # Errores específicos
        if len(errores) > 0:
            tipos_errores = {}
            for error in errores:
                tipo = error["tipo"]
                tipos_errores[tipo] = tipos_errores.get(tipo, 0) + 1
            
            if tipos_errores.get("omision", 0) > 2:
                feedback.append("Te saltaste algunas palabras. Intenta leer todas las palabras del texto.")
            
            if tipos_errores.get("sustitucion", 0) > 3:
                feedback.append("Hubo varias palabras que pronunciaste diferente. Vamos a practicarlas.")
        
        return " ".join(feedback)
    
    def _identify_practice_words(self, errores: List[Dict]) -> List[str]:
        """Identificar palabras que necesitan práctica"""
        palabras = set()
        
        for error in errores:
            if error["severidad"] >= 3:  # Solo errores significativos
                if error["palabra_original"]:
                    palabras.add(error["palabra_original"])
        
        # Limitar a las 5 palabras más problemáticas
        return list(palabras)[:5]
    
    def _get_active_model(self) -> str:
        """Obtener nombre del modelo activo"""
        if settings.USE_VOSK and self.vosk_model:
            return "Vosk"
        elif settings.USE_WHISPER and self.whisper_model:
            return f"Whisper-{settings.WHISPER_MODEL}"
        elif settings.USE_WAV2VEC and self.wav2vec_model:
            return "Wav2Vec2.0"
        return "Desconocido"


# Instancia global del servicio
speech_service = SpeechAnalysisService()