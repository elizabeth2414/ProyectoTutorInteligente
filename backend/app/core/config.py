from pydantic_settings import BaseSettings
from typing import List, Optional
from functools import lru_cache


class Settings(BaseSettings):
    """
    Configuración de la aplicación usando pydantic-settings
    """
    
    # ========================================
    # GENERAL
    # ========================================
    APP_NAME: str = "Plataforma de Lectura"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    
    # ========================================
    # SERVIDOR
    # ========================================
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://localhost:19006"
    ]
    
    # ========================================
    # BASE DE DATOS
    # ========================================
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "12345"
    DB_NAME: str = "proyecto_tutor"
    
    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
    
    # ========================================
    # SEGURIDAD
    # ========================================
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    BCRYPT_ROUNDS: int = 12
    
    # ========================================
    # ALMACENAMIENTO
    # ========================================
    STORAGE_TYPE: str = "local"  # local, s3, r2, b2, minio
    UPLOAD_DIR: str = "./uploads"
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB
    
    # S3 / R2 / B2
    S3_ENDPOINT_URL: Optional[str] = None
    S3_ACCESS_KEY: Optional[str] = None
    S3_SECRET_KEY: Optional[str] = None
    S3_BUCKET_NAME: Optional[str] = None
    S3_REGION: str = "auto"
    
    # MinIO
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: Optional[str] = None
    MINIO_SECRET_KEY: Optional[str] = None
    MINIO_BUCKET_NAME: str = "reading-platform"
    MINIO_SECURE: bool = False
    
    # ========================================
    # IA - SPEECH TO TEXT
    # ========================================
    VOSK_MODEL_PATH: str = "./ai_models/vosk/vosk-model-es-0.42"
    USE_VOSK: bool = True
    
    WHISPER_MODEL: str = "base"  # tiny, base, small, medium, large
    USE_WHISPER: bool = False
    
    WAV2VEC_MODEL: str = "facebook/wav2vec2-large-xlsr-53-spanish"
    USE_WAV2VEC: bool = False
    
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = None
    USE_GOOGLE_STT: bool = False
    
    # ========================================
    # TEXT-TO-SPEECH
    # ========================================
    TTS_ENGINE: str = "gtts"  # gtts, pyttsx3, google_cloud
    GOOGLE_CLOUD_TTS_KEY: Optional[str] = None
    TTS_LANGUAGE: str = "es"
    TTS_VOICE_SPEED: float = 1.0
    
    # ========================================
    # IA COMPRENSIÓN LECTORA
    # ========================================
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    OLLAMA_MODEL: str = "llama3.2"
    USE_OLLAMA: bool = True
    
    GEMINI_API_KEY: Optional[str] = None
    USE_GEMINI: bool = False
    
    OPENAI_API_KEY: Optional[str] = None
    USE_OPENAI: bool = False
    
    # ========================================
    # ANÁLISIS FONÉTICO
    # ========================================
    USE_PRAAT_ANALYSIS: bool = True
    PRAAT_ANALYSIS_DETAIL: str = "medium"  # low, medium, high
    
    MFA_MODEL_PATH: str = "./ai_models/mfa/spanish_mfa"
    USE_MFA: bool = False
    
    # ========================================
    # REDIS
    # ========================================
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None
    USE_REDIS: bool = False
    
    @property
    def REDIS_URL(self) -> str:
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
    
    # ========================================
    # CELERY
    # ========================================
    @property
    def CELERY_BROKER_URL(self) -> str:
        return self.REDIS_URL
    
    @property
    def CELERY_RESULT_BACKEND(self) -> str:
        return self.REDIS_URL
    
    # ========================================
    # EMAIL
    # ========================================
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: str = "noreply@reading-platform.com"
    EMAILS_FROM_NAME: str = "Plataforma de Lectura"
    
    # ========================================
    # WEBSOCKETS
    # ========================================
    WEBSOCKET_ENABLED: bool = True
    WEBSOCKET_PATH: str = "/ws"
    
    # ========================================
    # LOGGING
    # ========================================
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"
    LOG_ROTATION: str = "1 week"
    LOG_RETENTION: str = "1 month"
    
    # ========================================
    # LÍMITES
    # ========================================
    MAX_REQUESTS_PER_MINUTE: int = 60
    MAX_AUDIO_DURATION_SECONDS: int = 300  # 5 minutos
    
    # Análisis
    MIN_PRONUNCIATION_SCORE: float = 60.0
    MIN_PRACTICE_ITERATIONS: int = 3
    MAX_PRACTICE_ITERATIONS: int = 10
    
    # Gamificación
    POINTS_PER_READING: int = 100
    POINTS_PER_ACTIVITY: int = 50
    POINTS_PER_PERFECT_PRONUNCIATION: int = 200
    
    # ========================================
    # FEATURE FLAGS
    # ========================================
    ENABLE_AUDIO_RECORDING: bool = True
    ENABLE_REAL_TIME_FEEDBACK: bool = True
    ENABLE_PARENT_NOTIFICATIONS: bool = True
    ENABLE_TEACHER_ANALYTICS: bool = True
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Singleton para obtener configuración
    """
    return Settings()


# Instancia global de configuración
settings = get_settings()