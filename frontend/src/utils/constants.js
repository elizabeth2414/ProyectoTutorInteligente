// API Configuration
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
export const WS_URL = import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws';

// App Configuration
export const APP_NAME = import.meta.env.VITE_APP_NAME || 'Plataforma de Lectura';
export const APP_VERSION = import.meta.env.VITE_APP_VERSION || '1.0.0';
export const ENVIRONMENT = import.meta.env.VITE_ENVIRONMENT || 'development';

// Security
export const SESSION_TIMEOUT = parseInt(import.meta.env.VITE_SESSION_TIMEOUT) || 1800000; // 30 min
export const TOKEN_REFRESH_INTERVAL = 5 * 60 * 1000; // 5 minutos
export const MAX_LOGIN_ATTEMPTS = 5;
export const LOCKOUT_DURATION = 15 * 60 * 1000; // 15 minutos

// Storage Keys
export const STORAGE_PREFIX = import.meta.env.VITE_LOCAL_STORAGE_PREFIX || 'reading_platform_';
export const STORAGE_KEYS = {
  ACCESS_TOKEN: `${STORAGE_PREFIX}access_token`,
  REFRESH_TOKEN: `${STORAGE_PREFIX}refresh_token`,
  USER: `${STORAGE_PREFIX}user`,
  THEME: `${STORAGE_PREFIX}theme`,
  PREFERENCES: `${STORAGE_PREFIX}preferences`,
  LAST_ACTIVITY: `${STORAGE_PREFIX}last_activity`,
  LOGIN_ATTEMPTS: `${STORAGE_PREFIX}login_attempts`,
  LOCKOUT_UNTIL: `${STORAGE_PREFIX}lockout_until`,
};

// Routes
export const ROUTES = {
  HOME: '/',
  LOGIN: '/login',
  REGISTER: '/register',
  FORGOT_PASSWORD: '/forgot-password',
  LANDING: "/",
  
  // Estudiante
  STUDENT_DASHBOARD: '/student/dashboard',
  STUDENT_READING: '/student/reading/:contentId',
  STUDENT_PRACTICE: '/student/practice/:exerciseId',
  STUDENT_ACTIVITIES: '/student/activities',
  STUDENT_REWARDS: '/student/rewards',
  STUDENT_PROFILE: '/student/profile',
  
  // Docente
  TEACHER_DASHBOARD: '/teacher/dashboard',
  TEACHER_STUDENTS: '/teacher/students',
  TEACHER_CONTENTS: '/teacher/contents',
  TEACHER_REPORTS: '/teacher/reports',
  TEACHER_PROFILE: '/teacher/profile',
  
  // Padre
  PARENT_DASHBOARD: '/parent/dashboard',
  PARENT_CHILD: '/parent/child/:studentId',
  
  // Admin
  ADMIN_DASHBOARD: '/admin/dashboard',
  
  // Otros
  UNAUTHORIZED: '/unauthorized',
  NOT_FOUND: '/404',
};

// Roles
export const ROLES = {
  STUDENT: 'estudiante',
  TEACHER: 'docente',
  PARENT: 'padre',
  ADMIN: 'admin',
};

// Niveles de dificultad
export const DIFFICULTY_LEVELS = {
  1: { label: 'Muy Fácil', color: 'green' },
  2: { label: 'Fácil', color: 'blue' },
  3: { label: 'Medio', color: 'yellow' },
  4: { label: 'Difícil', color: 'orange' },
  5: { label: 'Muy Difícil', color: 'red' },
};

// Tipos de error
export const ERROR_TYPES = {
  SUSTITUCION: 'Sustitución',
  OMISION: 'Omisión',
  INSERCION: 'Inserción',
  PUNTUACION: 'Puntuación',
  ENTONACION: 'Entonación',
  VELOCIDAD: 'Velocidad',
  FLUIDEZ: 'Fluidez',
};

// Tipos de actividad
export const ACTIVITY_TYPES = {
  SOPA_LETRAS: 'Sopa de Letras',
  COMPLETAR_PALABRAS: 'Completar Palabras',
  PREGUNTAS: 'Preguntas',
  SECUENCIA: 'Secuencia',
  VERDADERO_FALSO: 'Verdadero/Falso',
  EMPAREJAMIENTO: 'Emparejamiento',
  MULTIPLE_CHOICE: 'Opción Múltiple',
  ORDENAR_ORACIONES: 'Ordenar Oraciones',
};

// Audio
export const AUDIO_CONFIG = {
  MAX_DURATION: parseInt(import.meta.env.VITE_MAX_AUDIO_DURATION) || 300,
  SAMPLE_RATE: 16000,
  BIT_RATE: 128,
  FORMAT: 'audio/mp3',
  MIME_TYPE: 'audio/mpeg',
};

// Validación
export const VALIDATION = {
  EMAIL_REGEX: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
  PASSWORD_MIN_LENGTH: 8,
  PASSWORD_REGEX: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&#])[A-Za-z\d@$!%*?&#]{8,}$/,
  NAME_MIN_LENGTH: 2,
  NAME_MAX_LENGTH: 50,
};

// Mensajes
export const MESSAGES = {
  SUCCESS: {
    LOGIN: 'Inicio de sesión exitoso',
    REGISTER: 'Registro exitoso',
    UPDATE: 'Actualización exitosa',
    DELETE: 'Eliminación exitosa',
    SAVE: 'Guardado exitoso',
  },
  ERROR: {
    GENERIC: 'Ocurrió un error. Intenta de nuevo.',
    NETWORK: 'Error de conexión. Verifica tu internet.',
    UNAUTHORIZED: 'No autorizado. Inicia sesión nuevamente.',
    FORBIDDEN: 'No tienes permisos para realizar esta acción.',
    NOT_FOUND: 'Recurso no encontrado.',
    VALIDATION: 'Por favor verifica los datos ingresados.',
    SESSION_EXPIRED: 'Tu sesión ha expirado. Inicia sesión nuevamente.',
    MAX_ATTEMPTS: 'Demasiados intentos fallidos. Intenta más tarde.',
  },
  WARNING: {
    UNSAVED_CHANGES: 'Tienes cambios sin guardar. ¿Deseas continuar?',
    DELETE_CONFIRM: '¿Estás seguro de eliminar este elemento?',
  },
};

// Puntuaciones
export const SCORE_RANGES = {
  EXCELLENT: { min: 90, label: 'Excelente', color: 'green', emoji: '🌟' },
  VERY_GOOD: { min: 80, label: 'Muy Bien', color: 'blue', emoji: '⭐' },
  GOOD: { min: 70, label: 'Bien', color: 'yellow', emoji: '👍' },
  FAIR: { min: 60, label: 'Regular', color: 'orange', emoji: '💪' },
  NEEDS_IMPROVEMENT: { min: 0, label: 'Necesita Práctica', color: 'red', emoji: '🚀' },
};

// Animaciones
export const ANIMATIONS = {
  FADE_IN: {
    initial: { opacity: 0 },
    animate: { opacity: 1 },
    exit: { opacity: 0 },
    transition: { duration: 0.3 },
  },
  SLIDE_UP: {
    initial: { opacity: 0, y: 20 },
    animate: { opacity: 1, y: 0 },
    exit: { opacity: 0, y: -20 },
    transition: { duration: 0.3 },
  },
  SCALE: {
    initial: { opacity: 0, scale: 0.8 },
    animate: { opacity: 1, scale: 1 },
    exit: { opacity: 0, scale: 0.8 },
    transition: { duration: 0.2 },
  },
};

// Tema
export const THEME = {
  COLORS: {
    PRIMARY: '#0ea5e9',
    SECONDARY: '#8b5cf6',
    SUCCESS: '#22c55e',
    WARNING: '#f59e0b',
    DANGER: '#ef4444',
    INFO: '#3b82f6',
  },
};

export default {
  API_URL,
  WS_URL,
  APP_NAME,
  APP_VERSION,
  STORAGE_KEYS,
  ROUTES,
  ROLES,
  MESSAGES,
};