import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import { Volume2, Ear, BookOpen, Target, Trophy, ArrowRight } from 'lucide-react';
import toast from 'react-hot-toast';
import Confetti from 'confetti-react';

import AudioRecorder from '@/components/student/AudioRecorder';
import AudioPlayer from '@/components/student/AudioPlayer';
import ReadingText from '@/components/student/ReadingText';
import PronunciationFeedback from '@/components/student/PronunciationFeedback';
import PracticeExercise from '@/components/student/PracticeExercise';

import { evaluationAPI, contentAPI } from '@/services/api';

const ReadingSession = () => {
  const { contentId } = useParams();
  const navigate = useNavigate();

  // Estados
  const [session, setSession] = useState(null);
  const [content, setContent] = useState(null);
  const [phase, setPhase] = useState('escuchando'); // escuchando, leyendo, practicando, completado
  const [evaluation, setEvaluation] = useState(null);
  const [practiceWords, setPracticeWords] = useState([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [audioListened, setAudioListened] = useState(false);
  const [showConfetti, setShowConfetti] = useState(false);

  // Cargar contenido y crear sesión
  useEffect(() => {
    loadContent();
  }, [contentId]);

  const loadContent = async () => {
    try {
      // Obtener contenido
      const { data: contentData } = await contentAPI.getById(contentId);
      setContent(contentData);

      // Crear sesión de lectura
      const { data: sessionData } = await evaluationAPI.startSession({
        estudiante_id: 1, // TODO: Obtener del contexto de autenticación
        contenido_id: parseInt(contentId),
      });
      setSession(sessionData);
      setPhase(sessionData.fase);
    } catch (error) {
      console.error('Error al cargar contenido:', error);
      toast.error('Error al cargar la lectura');
    }
  };

  const handleAudioListened = async () => {
    setAudioListened(true);
    toast.success('¡Excelente! Ahora es tu turno de leer 📖');

    // Actualizar sesión
    if (session) {
      try {
        await evaluationAPI.updateSession(session.id, {
          audio_referencia_escuchado: true,
        });
      } catch (error) {
        console.error('Error al actualizar sesión:', error);
      }
    }
  };

  const handleStartReading = async () => {
    setPhase('leyendo');
    
    // Actualizar sesión en backend
    if (session) {
      try {
        await evaluationAPI.updateSession(session.id, {
          fase: 'leyendo',
        });
      } catch (error) {
        console.error('Error al actualizar sesión:', error);
      }
    }
  };

  const handleRecordingComplete = async (audioBlob) => {
    setIsAnalyzing(true);

    try {
      // Crear FormData para enviar audio
      const formData = new FormData();
      formData.append('audio', audioBlob, 'recording.mp3');
      formData.append('estudiante_id', 1); // TODO: Obtener del contexto
      formData.append('contenido_id', contentId);
      if (session) {
        formData.append('sesion_id', session.id);
      }

      // Enviar para análisis
      const { data } = await evaluationAPI.analyzeAudio(formData);

      setEvaluation(data);

      // Verificar si necesita practicar
      if (data.debe_practicar) {
        setPhase('practicando');
        setPracticeWords(data.palabras_practicar);
        toast.info('¡Vamos a practicar algunas palabras! 💪');
      } else {
        // ¡Completado con éxito!
        setPhase('completado');
        setShowConfetti(true);
        setTimeout(() => setShowConfetti(false), 5000);
        toast.success(data.mensaje_motivacional);
      }
    } catch (error) {
      console.error('Error al analizar audio:', error);
      toast.error('Error al analizar tu lectura. Intenta de nuevo.');
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handlePracticeComplete = async () => {
    toast.success('¡Excelente práctica! Ahora intenta leer todo de nuevo 🌟');
    setPhase('leyendo');
    setPracticeWords([]);

    // Actualizar sesión
    if (session) {
      try {
        await evaluationAPI.updateSession(session.id, {
          fase: 'leyendo',
          ejercicios_pendientes: 0,
        });
      } catch (error) {
        console.error('Error al actualizar sesión:', error);
      }
    }
  };

  const handleFinish = () => {
    navigate('/student/dashboard');
  };

  if (!content || !session) {
    return (
      <div className="flex items-center justify-center min-h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 p-6">
      {/* Confetti cuando completa */}
      {showConfetti && (
        <Confetti
          width={window.innerWidth}
          height={window.innerHeight}
          recycle={false}
          numberOfPieces={500}
        />
      )}

      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-4">
            <h1 className="text-3xl font-bold text-gray-800">{content.titulo}</h1>
            <div className="flex items-center space-x-2">
              <div className="px-4 py-2 bg-white rounded-lg shadow">
                <span className="text-sm text-gray-600">Nivel: </span>
                <span className="font-bold text-primary-600">{content.nivel_dificultad}/5</span>
              </div>
            </div>
          </div>

          {/* Progress Steps */}
          <div className="flex items-center justify-center space-x-4">
            {['escuchando', 'leyendo', 'practicando', 'completado'].map((step, index) => {
              const isActive = phase === step;
              const isCompleted = ['escuchando', 'leyendo', 'practicando', 'completado'].indexOf(phase) > index;
              
              return (
                <div key={step} className="flex items-center">
                  <div className={`
                    w-10 h-10 rounded-full flex items-center justify-center font-bold
                    ${isActive ? 'bg-primary-500 text-white' : ''}
                    ${isCompleted ? 'bg-green-500 text-white' : ''}
                    ${!isActive && !isCompleted ? 'bg-gray-200 text-gray-400' : ''}
                  `}>
                    {index + 1}
                  </div>
                  {index < 3 && (
                    <div className={`w-16 h-1 mx-2 ${isCompleted ? 'bg-green-500' : 'bg-gray-200'}`} />
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* Content Area */}
        <AnimatePresence mode="wait">
          {/* FASE 1: ESCUCHANDO */}
          {phase === 'escuchando' && (
            <motion.div
              key="escuchando"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-6"
            >
              <div className="bg-white rounded-2xl shadow-xl p-8">
                <div className="text-center mb-6">
                  <Ear className="w-16 h-16 text-primary-500 mx-auto mb-4" />
                  <h2 className="text-2xl font-bold text-gray-800 mb-2">
                    Paso 1: Escucha con atención
                  </h2>
                  <p className="text-gray-600">
                    Primero, escucha cómo se lee el texto correctamente
                  </p>
                </div>

                <AudioPlayer
                  audioUrl={content.audio_url}
                  onComplete={handleAudioListened}
                />
              </div>

              {audioListened && (
                <motion.div
                  initial={{ opacity: 0, scale: 0.9 }}
                  animate={{ opacity: 1, scale: 1 }}
                  className="text-center"
                >
                  <button
                    onClick={handleStartReading}
                    className="px-8 py-4 bg-gradient-to-r from-primary-500 to-primary-600 
                             text-white rounded-xl font-bold text-lg shadow-lg hover:shadow-xl 
                             transform hover:scale-105 transition-all flex items-center mx-auto space-x-2"
                  >
                    <BookOpen size={24} />
                    <span>¡Ahora es tu turno!</span>
                    <ArrowRight size={24} />
                  </button>
                </motion.div>
              )}
            </motion.div>
          )}

          {/* FASE 2: LEYENDO */}
          {phase === 'leyendo' && (
            <motion.div
              key="leyendo"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-6"
            >
              {/* Texto a leer */}
              <ReadingText
                text={content.contenido}
                highlightWords={practiceWords}
              />

              {/* Grabador */}
              <AudioRecorder
                onRecordingComplete={handleRecordingComplete}
                isAnalyzing={isAnalyzing}
              />

              {/* Feedback si ya hay evaluación */}
              {evaluation && (
                <PronunciationFeedback evaluation={evaluation} />
              )}
            </motion.div>
          )}

          {/* FASE 3: PRACTICANDO */}
          {phase === 'practicando' && (
            <motion.div
              key="practicando"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              className="space-y-6"
            >
              <div className="bg-white rounded-2xl shadow-xl p-8">
                <div className="text-center mb-6">
                  <Target className="w-16 h-16 text-orange-500 mx-auto mb-4" />
                  <h2 className="text-2xl font-bold text-gray-800 mb-2">
                    ¡Practiquemos juntos!
                  </h2>
                  <p className="text-gray-600">
                    Vamos a mejorar estas palabras específicas
                  </p>
                </div>

                <PracticeExercise
                  words={practiceWords}
                  fullText={content.contenido}
                  onComplete={handlePracticeComplete}
                />
              </div>
            </motion.div>
          )}

          {/* FASE 4: COMPLETADO */}
          {phase === 'completado' && (
            <motion.div
              key="completado"
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.8 }}
              className="text-center"
            >
              <div className="bg-white rounded-2xl shadow-xl p-12">
                <Trophy className="w-24 h-24 text-yellow-500 mx-auto mb-6" />
                <h2 className="text-4xl font-bold text-gray-800 mb-4">
                  ¡Felicitaciones! 🎉
                </h2>
                <p className="text-xl text-gray-600 mb-8">
                  Has completado esta lectura exitosamente
                </p>

                {evaluation && (
                  <div className="grid grid-cols-3 gap-4 mb-8">
                    <div className="bg-green-50 rounded-lg p-4">
                      <div className="text-3xl font-bold text-green-600">
                        {evaluation.puntuacion_general.toFixed(0)}%
                      </div>
                      <div className="text-sm text-gray-600">Pronunciación</div>
                    </div>
                    <div className="bg-blue-50 rounded-lg p-4">
                      <div className="text-3xl font-bold text-blue-600">
                        +{evaluation.puntuacion_general >= 90 ? 200 : 100}
                      </div>
                      <div className="text-sm text-gray-600">Puntos</div>
                    </div>
                    <div className="bg-purple-50 rounded-lg p-4">
                      <div className="text-3xl font-bold text-purple-600">
                        ⭐⭐⭐
                      </div>
                      <div className="text-sm text-gray-600">Estrellas</div>
                    </div>
                  </div>
                )}

                <button
                  onClick={handleFinish}
                  className="px-8 py-4 bg-gradient-to-r from-primary-500 to-primary-600 
                           text-white rounded-xl font-bold text-lg shadow-lg hover:shadow-xl 
                           transform hover:scale-105 transition-all"
                >
                  Volver al inicio
                </button>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};

export default ReadingSession;