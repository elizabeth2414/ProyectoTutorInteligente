import axios from 'axios';
import Cookies from 'js-cookie';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';

// Crear instancia de axios
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 30000, // 30 segundos
});

// Interceptor para agregar token en cada request
api.interceptors.request.use(
  (config) => {
    const token = Cookies.get('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Interceptor para manejar respuestas y errores
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Si el token expiró, intentar refrescar
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = Cookies.get('refresh_token');
        if (refreshToken) {
          const { data } = await axios.post(`${API_URL}/auth/refresh`, {
            refresh_token: refreshToken,
          });
          
          Cookies.set('access_token', data.access_token);
          
          originalRequest.headers.Authorization = `Bearer ${data.access_token}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // Si falla el refresh, limpiar tokens y redirigir a login
        Cookies.remove('access_token');
        Cookies.remove('refresh_token');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

// ========================================
// AUTH
// ========================================
export const authAPI = {
  login: (credentials) => api.post('/auth/login', credentials),
  register: (userData) => api.post('/auth/register', userData),
  logout: () => api.post('/auth/logout'),
  refreshToken: (refreshToken) => api.post('/auth/refresh', { refresh_token: refreshToken }),
  getCurrentUser: () => api.get('/auth/me'),
};

// ========================================
// ESTUDIANTES
// ========================================
export const studentAPI = {
  getAll: () => api.get('/estudiantes'),
  getById: (id) => api.get(`/estudiantes/${id}`),
  create: (data) => api.post('/estudiantes', data),
  update: (id, data) => api.patch(`/estudiantes/${id}`, data),
  delete: (id) => api.delete(`/estudiantes/${id}`),
  getProgress: (id) => api.get(`/estudiantes/${id}/progreso`),
  getRewards: (id) => api.get(`/estudiantes/${id}/recompensas`),
  getActivities: (id) => api.get(`/estudiantes/${id}/actividades`),
};

// ========================================
// CONTENIDOS
// ========================================
export const contentAPI = {
  getAll: (params) => api.get('/contenidos', { params }),
  getById: (id) => api.get(`/contenidos/${id}`),
  create: (data) => api.post('/contenidos', data),
  update: (id, data) => api.patch(`/contenidos/${id}`, data),
  delete: (id) => api.delete(`/contenidos/${id}`),
  getByCategory: (categoryId) => api.get(`/contenidos/categoria/${categoryId}`),
  getByLevel: (level) => api.get(`/contenidos/nivel/${level}`),
};

// ========================================
// EVALUACIONES
// ========================================
export const evaluationAPI = {
  // Iniciar sesión de lectura
  startSession: (data) => api.post('/evaluaciones/sesion/iniciar', data),
  
  // Actualizar sesión
  updateSession: (sessionId, data) => api.patch(`/evaluaciones/sesion/${sessionId}`, data),
  
  // Analizar audio del estudiante
  analyzeAudio: (formData) => {
    return api.post('/evaluaciones/analizar-audio', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 120000, // 2 minutos para procesamiento de audio
    });
  },
  
  // Obtener evaluaciones de un estudiante
  getByStudent: (studentId) => api.get(`/evaluaciones/estudiante/${studentId}`),
  
  // Obtener detalle completo de una evaluación
  getDetail: (evaluationId) => api.get(`/evaluaciones/${evaluationId}/detalle`),
};

// ========================================
// EJERCICIOS
// ========================================
export const exerciseAPI = {
  getByStudent: (studentId) => api.get(`/ejercicios/estudiante/${studentId}`),
  getById: (id) => api.get(`/ejercicios/${id}`),
  complete: (id, data) => api.post(`/ejercicios/${id}/completar`, data),
  submitResult: (exerciseId, data) => api.post(`/ejercicios/${exerciseId}/resultado`, data),
};

// ========================================
// ACTIVIDADES (Comprensión lectora)
// ========================================
export const activityAPI = {
  getByContent: (contentId) => api.get(`/actividades/contenido/${contentId}`),
  getById: (id) => api.get(`/actividades/${id}`),
  submitAnswer: (activityId, data) => api.post(`/actividades/${activityId}/responder`, data),
  getProgress: (studentId, activityId) => api.get(`/actividades/${activityId}/progreso/${studentId}`),
};

// ========================================
// GAMIFICACIÓN
// ========================================
export const gamificationAPI = {
  getLevel: (studentId) => api.get(`/gamificacion/nivel/${studentId}`),
  getRewards: (studentId) => api.get(`/gamificacion/recompensas/${studentId}`),
  getDailyMissions: (studentId) => api.get(`/gamificacion/misiones/${studentId}`),
  claimReward: (rewardId) => api.post(`/gamificacion/recompensas/${rewardId}/reclamar`),
};

// ========================================
// DOCENTES
// ========================================
export const teacherAPI = {
  getStudents: () => api.get('/docentes/estudiantes'),
  getStatistics: () => api.get('/docentes/estadisticas'),
  createStudent: (data) => api.post('/docentes/estudiantes/crear', data),
  getCourses: () => api.get('/docentes/cursos'),
  createCourse: (data) => api.post('/docentes/cursos', data),
  getReports: (params) => api.get('/docentes/reportes', { params }),
};

// ========================================
// PADRES
// ========================================
export const parentAPI = {
  getChildren: () => api.get('/padres/hijos'),
  getChildProgress: (childId) => api.get(`/padres/hijos/${childId}/progreso`),
  getChildActivities: (childId) => api.get(`/padres/hijos/${childId}/actividades`),
  getNotifications: () => api.get('/padres/notificaciones'),
};

// ========================================
// UPLOAD
// ========================================
export const uploadAPI = {
  uploadAudio: (file, onUploadProgress) => {
    const formData = new FormData();
    formData.append('file', file);
    
    return api.post('/upload/audio', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress,
    });
  },
  
  uploadImage: (file) => {
    const formData = new FormData();
    formData.append('file', file);
    
    return api.post('/upload/image', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
  },
};

export default api;