import CryptoJS from 'crypto-js';
import { STORAGE_KEYS, SESSION_TIMEOUT, MAX_LOGIN_ATTEMPTS, LOCKOUT_DURATION } from './constants';

// Clave de encriptación (en producción debería ser más compleja y estar en variable de entorno)
const ENCRYPTION_KEY = import.meta.env.VITE_ENCRYPTION_KEY || 'reading-platform-2024-secret-key';

/**
 * Encriptar datos usando AES
 */
export const encrypt = (data) => {
  try {
    const jsonData = JSON.stringify(data);
    const encrypted = CryptoJS.AES.encrypt(jsonData, ENCRYPTION_KEY).toString();
    return encrypted;
  } catch (error) {
    console.error('Error al encriptar:', error);
    return null;
  }
};

/**
 * Desencriptar datos
 */
export const decrypt = (encryptedData) => {
  try {
    const bytes = CryptoJS.AES.decrypt(encryptedData, ENCRYPTION_KEY);
    const decryptedData = bytes.toString(CryptoJS.enc.Utf8);
    return JSON.parse(decryptedData);
  } catch (error) {
    console.error('Error al desencriptar:', error);
    return null;
  }
};

/**
 * Guardar en localStorage de forma segura (encriptado)
 */
export const secureStorage = {
  setItem: (key, value) => {
    try {
      const encrypted = encrypt(value);
      if (encrypted) {
        localStorage.setItem(key, encrypted);
        return true;
      }
      return false;
    } catch (error) {
      console.error('Error al guardar en storage:', error);
      return false;
    }
  },

  getItem: (key) => {
    try {
      const encrypted = localStorage.getItem(key);
      if (!encrypted) return null;
      return decrypt(encrypted);
    } catch (error) {
      console.error('Error al leer de storage:', error);
      return null;
    }
  },

  removeItem: (key) => {
    try {
      localStorage.removeItem(key);
      return true;
    } catch (error) {
      console.error('Error al eliminar de storage:', error);
      return false;
    }
  },

  clear: () => {
    try {
      // Solo limpiar items de nuestra app
      Object.values(STORAGE_KEYS).forEach(key => {
        localStorage.removeItem(key);
      });
      return true;
    } catch (error) {
      console.error('Error al limpiar storage:', error);
      return false;
    }
  },
};

/**
 * Sanitizar entrada de usuario (prevenir XSS)
 */
export const sanitizeInput = (input) => {
  if (typeof input !== 'string') return input;
  
  return input
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#x27;')
    .replace(/\//g, '&#x2F;');
};

/**
 * Validar email
 */
export const validateEmail = (email) => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

/**
 * Validar contraseña fuerte
 * - Mínimo 8 caracteres
 * - Al menos una mayúscula
 * - Al menos una minúscula
 * - Al menos un número
 * - Al menos un caracter especial
 */
export const validatePassword = (password) => {
  const minLength = password.length >= 8;
  const hasUpperCase = /[A-Z]/.test(password);
  const hasLowerCase = /[a-z]/.test(password);
  const hasNumber = /\d/.test(password);
  const hasSpecialChar = /[@$!%*?&#]/.test(password);

  return {
    isValid: minLength && hasUpperCase && hasLowerCase && hasNumber && hasSpecialChar,
    errors: {
      minLength,
      hasUpperCase,
      hasLowerCase,
      hasNumber,
      hasSpecialChar,
    },
  };
};

/**
 * Generar contraseña segura aleatoria
 */
export const generateSecurePassword = (length = 12) => {
  const uppercase = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
  const lowercase = 'abcdefghijklmnopqrstuvwxyz';
  const numbers = '0123456789';
  const special = '@$!%*?&#';
  const all = uppercase + lowercase + numbers + special;

  let password = '';
  
  // Asegurar que tenga al menos uno de cada tipo
  password += uppercase[Math.floor(Math.random() * uppercase.length)];
  password += lowercase[Math.floor(Math.random() * lowercase.length)];
  password += numbers[Math.floor(Math.random() * numbers.length)];
  password += special[Math.floor(Math.random() * special.length)];

  // Llenar el resto
  for (let i = password.length; i < length; i++) {
    password += all[Math.floor(Math.random() * all.length)];
  }

  // Mezclar
  return password.split('').sort(() => Math.random() - 0.5).join('');
};

/**
 * Verificar fuerza de contraseña
 */
export const getPasswordStrength = (password) => {
  let strength = 0;
  const checks = validatePassword(password).errors;

  if (checks.minLength) strength++;
  if (checks.hasUpperCase) strength++;
  if (checks.hasLowerCase) strength++;
  if (checks.hasNumber) strength++;
  if (checks.hasSpecialChar) strength++;

  if (password.length >= 12) strength++;
  if (password.length >= 16) strength++;

  const levels = {
    0: { label: 'Muy Débil', color: 'red', percentage: 0 },
    1: { label: 'Muy Débil', color: 'red', percentage: 20 },
    2: { label: 'Débil', color: 'orange', percentage: 40 },
    3: { label: 'Aceptable', color: 'yellow', percentage: 60 },
    4: { label: 'Buena', color: 'blue', percentage: 80 },
    5: { label: 'Fuerte', color: 'green', percentage: 90 },
    6: { label: 'Muy Fuerte', color: 'green', percentage: 95 },
    7: { label: 'Excelente', color: 'green', percentage: 100 },
  };

  return levels[strength] || levels[0];
};

/**
 * Manejar intentos de login fallidos
 */
export const loginAttempts = {
  increment: () => {
    const attempts = secureStorage.getItem(STORAGE_KEYS.LOGIN_ATTEMPTS) || 0;
    const newAttempts = attempts + 1;
    
    secureStorage.setItem(STORAGE_KEYS.LOGIN_ATTEMPTS, newAttempts);

    if (newAttempts >= MAX_LOGIN_ATTEMPTS) {
      const lockoutUntil = Date.now() + LOCKOUT_DURATION;
      secureStorage.setItem(STORAGE_KEYS.LOCKOUT_UNTIL, lockoutUntil);
      return { locked: true, attempts: newAttempts };
    }

    return { locked: false, attempts: newAttempts };
  },

  reset: () => {
    secureStorage.removeItem(STORAGE_KEYS.LOGIN_ATTEMPTS);
    secureStorage.removeItem(STORAGE_KEYS.LOCKOUT_UNTIL);
  },

  isLocked: () => {
    const lockoutUntil = secureStorage.getItem(STORAGE_KEYS.LOCKOUT_UNTIL);
    if (!lockoutUntil) return false;

    if (Date.now() < lockoutUntil) {
      const remainingTime = Math.ceil((lockoutUntil - Date.now()) / 1000 / 60);
      return { locked: true, remainingMinutes: remainingTime };
    }

    // Lockout expirado, limpiar
    loginAttempts.reset();
    return false;
  },

  getAttempts: () => {
    return secureStorage.getItem(STORAGE_KEYS.LOGIN_ATTEMPTS) || 0;
  },
};

/**
 * Verificar si la sesión está activa
 */
export const isSessionActive = () => {
  const lastActivity = secureStorage.getItem(STORAGE_KEYS.LAST_ACTIVITY);
  if (!lastActivity) return false;

  const timeSinceLastActivity = Date.now() - lastActivity;
  return timeSinceLastActivity < SESSION_TIMEOUT;
};

/**
 * Actualizar última actividad
 */
export const updateLastActivity = () => {
  secureStorage.setItem(STORAGE_KEYS.LAST_ACTIVITY, Date.now());
};

/**
 * Verificar tokens
 */
export const hasValidTokens = () => {
  const accessToken = secureStorage.getItem(STORAGE_KEYS.ACCESS_TOKEN);
  const refreshToken = secureStorage.getItem(STORAGE_KEYS.REFRESH_TOKEN);
  
  return !!(accessToken && refreshToken);
};

/**
 * Limpiar sesión completamente
 */
export const clearSession = () => {
  secureStorage.clear();
};

/**
 * Prevenir inyección SQL en inputs (básico)
 */
export const preventSQLInjection = (input) => {
  if (typeof input !== 'string') return input;
  
  const sqlKeywords = [
    'SELECT', 'INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER',
    'EXEC', 'EXECUTE', 'SCRIPT', 'JAVASCRIPT', 'UNION', 'WHERE', '--', ';'
  ];

  const upperInput = input.toUpperCase();
  const containsSQLKeyword = sqlKeywords.some(keyword => 
    upperInput.includes(keyword)
  );

  if (containsSQLKeyword) {
    console.warn('Posible intento de SQL Injection detectado');
    return '';
  }

  return input;
};

/**
 * Generar token CSRF (Cross-Site Request Forgery)
 */
export const generateCSRFToken = () => {
  return CryptoJS.lib.WordArray.random(32).toString();
};

/**
 * Hash de contraseña (solo para comparaciones en frontend, NO para enviar al backend)
 */
export const hashPassword = (password) => {
  return CryptoJS.SHA256(password).toString();
};

/**
 * Verificar integridad de datos
 */
export const verifyDataIntegrity = (data, hash) => {
  const calculatedHash = CryptoJS.SHA256(JSON.stringify(data)).toString();
  return calculatedHash === hash;
};

/**
 * Ofuscar información sensible para logs
 */
export const obfuscate = (text, visibleChars = 4) => {
  if (!text || text.length <= visibleChars) return '*'.repeat(text?.length || 4);
  
  const visible = text.slice(-visibleChars);
  const hidden = '*'.repeat(text.length - visibleChars);
  return hidden + visible;
};

/**
 * Detectar navegación privada/incógnito
 */
export const isPrivateMode = () => {
  return new Promise((resolve) => {
    const test = 'test';
    try {
      localStorage.setItem(test, test);
      localStorage.removeItem(test);
      resolve(false);
    } catch (e) {
      resolve(true);
    }
  });
};

export default {
  encrypt,
  decrypt,
  secureStorage,
  sanitizeInput,
  validateEmail,
  validatePassword,
  generateSecurePassword,
  getPasswordStrength,
  loginAttempts,
  isSessionActive,
  updateLastActivity,
  hasValidTokens,
  clearSession,
  preventSQLInjection,
  generateCSRFToken,
  hashPassword,
  verifyDataIntegrity,
  obfuscate,
  isPrivateMode,
};