
CREATE TABLE usuario (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    nombre VARCHAR(100) NOT NULL,
    apellido VARCHAR(100) NOT NULL,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    ultimo_login TIMESTAMP WITH TIME ZONE,
    intentos_login INTEGER DEFAULT 0,
    bloqueado BOOLEAN DEFAULT FALSE,
    fecha_actualizacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL,
    -- Opciones de seguridad
    otp_secret VARCHAR(255),
    otp_habilitado BOOLEAN DEFAULT FALSE
);

COMMENT ON TABLE usuario IS 'Tabla principal de usuarios (docentes, padres que inician sesion y administradores). Los estudiantes no inician sesion con su usuario general salvo que tengan credenciales creadas por el docente.';

-- Tabla para almacenar contraseñas anteriores (política de seguridad)
CREATE TABLE contrasena_anterior (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    password_hash_old VARCHAR(255) NOT NULL,
    fecha_cambio TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_contrasena_usuario ON contrasena_anterior(usuario_id);

-- =========================
-- ROLES (flexible)
-- =========================
CREATE TABLE usuario_rol (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    rol VARCHAR(50) NOT NULL CHECK (rol IN ('estudiante', 'docente', 'padre', 'admin')),
    fecha_asignacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_expiracion TIMESTAMP WITH TIME ZONE,
    activo BOOLEAN DEFAULT TRUE
);

-- =========================
-- TABLAS ESPECÍFICAS
-- =========================

-- Docente: los docentes SÍ se registran (pueden crearse por admin)
CREATE TABLE docente (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT UNIQUE NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    especialidad VARCHAR(100),
    grado_academico VARCHAR(100),
    institucion VARCHAR(200),
    fecha_contratacion DATE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE
);
COMMENT ON TABLE docente IS 'Registro de docentes. Un docente puede crear estudiantes y padres desde su cuenta en la capa de aplicación.';

-- Padre: en este diseño los padres pueden tener usuario propio (si el docente decide crearle credenciales)
CREATE TABLE padre (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT UNIQUE REFERENCES usuario(id) ON DELETE SET NULL, -- puede ser NULL si el docente crea acceso sin credenciales
    telefono_contacto VARCHAR(20),
    parentesco VARCHAR(20) CHECK (parentesco IN ('padre', 'madre', 'tutor', 'otro')),
    notificaciones_activas BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);
COMMENT ON TABLE padre IS 'Registro de padres/tutores. Pueden o no tener credenciales propias según decisión del docente.';

-- Estudiante: CREADO ÚNICAMENTE POR DOCENTE (en la práctica se valida en backend)
CREATE TABLE estudiante (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT UNIQUE REFERENCES usuario(id) ON DELETE SET NULL, -- opcional: si el docente crea credenciales para el niño
    docente_id BIGINT NOT NULL REFERENCES docente(id) ON DELETE CASCADE,
    fecha_nacimiento DATE NOT NULL,
    nivel_educativo INTEGER NOT NULL CHECK (nivel_educativo BETWEEN 1 AND 6),
    necesidades_especiales TEXT,
    avatar_url VARCHAR(500),
    configuracion JSONB DEFAULT '{"sonidos": true, "animaciones": true, "dificultad": "media"}',
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL,
    transferible BOOLEAN DEFAULT TRUE
);
COMMENT ON TABLE estudiante IS 'Estudiantes pertenecen a un docente (docente_id NOT NULL). Los registros deben crearse desde la cuenta del docente via API.';

-- Tabla para relacionar acceso de padre a estudiante (permitir acceso "familiar" sin crear usuario separado)
CREATE TABLE acceso_padre (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    padre_id BIGINT REFERENCES padre(id) ON DELETE SET NULL,
    email_padre VARCHAR(255), -- opcional si no hay padre.usuario_id
    rol_padre VARCHAR(50) DEFAULT 'padre',
    puede_ver_progreso BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Índice único: evitar duplicados por padre_id
CREATE UNIQUE INDEX uniq_acceso_padre_por_id
ON acceso_padre(estudiante_id, padre_id)
WHERE padre_id IS NOT NULL;

-- Índice único: evitar duplicados por email
CREATE UNIQUE INDEX uniq_acceso_padre_por_email
ON acceso_padre(estudiante_id, email_padre)
WHERE email_padre IS NOT NULL;
-- =========================
-- ESTRUCTURA ACADÉMICA
-- =========================
CREATE TABLE curso (
    id BIGSERIAL PRIMARY KEY,
    docente_id BIGINT NOT NULL REFERENCES docente(id) ON DELETE CASCADE,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    nivel INTEGER NOT NULL CHECK (nivel BETWEEN 1 AND 6),
    codigo_acceso VARCHAR(50) UNIQUE,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    configuracion JSONB DEFAULT '{"max_estudiantes": 30, "publico": false}',
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

CREATE TABLE estudiante_curso (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    curso_id BIGINT NOT NULL REFERENCES curso(id) ON DELETE CASCADE,
    fecha_inscripcion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    estado VARCHAR(20) DEFAULT 'activo' CHECK (estado IN ('activo', 'inactivo', 'suspendido')),
    UNIQUE(estudiante_id, curso_id)
);

-- =========================
-- CATEGORÍAS Y CONTENIDO
-- =========================
CREATE TABLE categoria_lectura (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    edad_minima INTEGER NOT NULL CHECK (edad_minima >= 5),
    edad_maxima INTEGER NOT NULL CHECK (edad_maxima <= 12),
    color VARCHAR(7) DEFAULT '#3498db',
    icono VARCHAR(100),
    activo BOOLEAN DEFAULT TRUE,
    creado_en TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL,
    CHECK (edad_maxima >= edad_minima)
);

CREATE TABLE contenido_lectura (
    id BIGSERIAL PRIMARY KEY,
    curso_id BIGINT REFERENCES curso(id) ON DELETE SET NULL,
    docente_id BIGINT REFERENCES docente(id) ON DELETE SET NULL,
    categoria_id BIGINT REFERENCES categoria_lectura(id) ON DELETE SET NULL,
    titulo VARCHAR(300) NOT NULL,
    contenido TEXT NOT NULL,
    audio_url VARCHAR(500),
    duracion_audio INTEGER, -- en segundos
    nivel_dificultad INTEGER NOT NULL CHECK (nivel_dificultad BETWEEN 1 AND 5),
    edad_recomendada INTEGER NOT NULL CHECK (edad_recomendada BETWEEN 5 AND 12),
    palabras_clave TEXT[],
    etiquetas JSONB DEFAULT '[]',
    por_defecto BOOLEAN DEFAULT FALSE,
    publico BOOLEAN DEFAULT FALSE,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_actualizacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    activo BOOLEAN DEFAULT TRUE,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

-- Trigger para actualizar fecha_actualizacion en contenido_lectura
CREATE OR REPLACE FUNCTION actualizar_fecha_actualizacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_actualizacion = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_contenido_actualizacion
    BEFORE UPDATE ON contenido_lectura
    FOR EACH ROW
    EXECUTE FUNCTION actualizar_fecha_actualizacion();

-- =========================
-- SISTEMA DE EVALUACIÓN Y PRONUNCIACIÓN
-- =========================
CREATE TABLE evaluacion_lectura (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    contenido_id BIGINT NOT NULL REFERENCES contenido_lectura(id) ON DELETE CASCADE,
    fecha_evaluacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    puntuacion_pronunciacion FLOAT CHECK (puntuacion_pronunciacion >= 0 AND puntuacion_pronunciacion <= 100),
    velocidad_lectura FLOAT, -- palabras por minuto
    fluidez FLOAT, -- porcentaje de fluidez
    precision_palabras FLOAT,
    retroalimentacion_ia TEXT,
    audio_url VARCHAR(500),
    duracion_audio INTEGER, -- en segundos
    estado VARCHAR(20) DEFAULT 'completado' CHECK (estado IN ('completado', 'en_progreso', 'cancelado')),
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

-- Tabla para almacenar resultados de análisis realizado por la IA
CREATE TABLE analisis_ia (
    id BIGSERIAL PRIMARY KEY,
    evaluacion_id BIGINT NOT NULL REFERENCES evaluacion_lectura(id) ON DELETE CASCADE,
    modelo_usado VARCHAR(100),
    precision_global FLOAT,
    palabras_detectadas JSONB, -- array con palabras detectadas y su info
    errores_detectados JSONB,  -- resumen de errores
    tiempo_procesamiento FLOAT, -- en segundos
    fecha_analisis TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Intentos de lectura
CREATE TABLE intento_lectura (
    id BIGSERIAL PRIMARY KEY,
    evaluacion_id BIGINT NOT NULL REFERENCES evaluacion_lectura(id) ON DELETE CASCADE,
    numero_intento INTEGER NOT NULL CHECK (numero_intento >= 1),
    puntuacion_pronunciacion FLOAT CHECK (puntuacion_pronunciacion >= 0 AND puntuacion_pronunciacion <= 100),
    velocidad_lectura FLOAT,
    fluidez FLOAT,
    audio_url VARCHAR(500),
    fecha_intento TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(evaluacion_id, numero_intento)
);

-- Detalles por palabra
CREATE TABLE detalle_evaluacion (
    id BIGSERIAL PRIMARY KEY,
    evaluacion_id BIGINT NOT NULL REFERENCES evaluacion_lectura(id) ON DELETE CASCADE,
    palabra VARCHAR(100) NOT NULL,
    posicion_en_texto INTEGER NOT NULL,
    precision_pronunciacion FLOAT CHECK (precision_pronunciacion >= 0 AND precision_pronunciacion <= 100),
    retroalimentacion_palabra VARCHAR(300),
    timestamp_inicio FLOAT, -- en segundos desde inicio del audio
    timestamp_fin FLOAT,    -- en segundos desde inicio del audio
    tipo_tokenizacion VARCHAR(50) -- por ejemplo: 'palabra', 'signo', 'puntuacion'
);

-- Errores específicos
CREATE TABLE error_pronunciacion (
    id BIGSERIAL PRIMARY KEY,
    detalle_evaluacion_id BIGINT NOT NULL REFERENCES detalle_evaluacion(id) ON DELETE CASCADE,
    tipo_error VARCHAR(50) NOT NULL CHECK (tipo_error IN ('sustitucion', 'omision', 'insercion', 'puntuacion', 'entonacion', 'velocidad', 'fluidez')),
    palabra_original VARCHAR(100),
    palabra_detectada VARCHAR(100),
    timestamp_inicio FLOAT,
    timestamp_fin FLOAT,
    severidad INTEGER CHECK (severidad >= 1 AND severidad <= 5),
    sugerencia_correccion TEXT
);

-- =========================
-- EJERCICIOS DE PRÁCTICA
-- =========================
CREATE TABLE ejercicio_practica (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    evaluacion_id BIGINT NOT NULL REFERENCES evaluacion_lectura(id) ON DELETE CASCADE,
    tipo_ejercicio VARCHAR(50) NOT NULL CHECK (tipo_ejercicio IN ('palabras_aisladas', 'oraciones', 'ritmo', 'entonacion', 'puntuacion')),
    palabras_objetivo TEXT[] NOT NULL,
    texto_practica TEXT NOT NULL,
    dificultad INTEGER CHECK (dificultad BETWEEN 1 AND 3),
    completado BOOLEAN DEFAULT FALSE,
    intentos INTEGER DEFAULT 0,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_completacion TIMESTAMP WITH TIME ZONE,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

CREATE TABLE resultado_ejercicio (
    id BIGSERIAL PRIMARY KEY,
    ejercicio_id BIGINT NOT NULL REFERENCES ejercicio_practica(id) ON DELETE CASCADE,
    puntuacion FLOAT CHECK (puntuacion >= 0 AND puntuacion <= 100),
    audio_url VARCHAR(500),
    retroalimentacion_ia TEXT,
    errores_corregidos INTEGER DEFAULT 0,
    tiempo_practica INTEGER, -- en segundos
    fecha_completacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- ACTIVIDADES DE COMPRENSIÓN
-- =========================
CREATE TABLE actividad (
    id BIGSERIAL PRIMARY KEY,
    contenido_id BIGINT NOT NULL REFERENCES contenido_lectura(id) ON DELETE CASCADE,
    tipo VARCHAR(50) NOT NULL CHECK (tipo IN (
        'sopa_letras', 'completar_palabras', 'preguntas', 'secuencia', 
        'verdadero_falso', 'emparejamiento', 'multiple_choice', 'ordenar_oraciones'
    )),
    titulo VARCHAR(200) NOT NULL,
    descripcion TEXT,
    configuracion JSONB NOT NULL,
    puntos_maximos INTEGER NOT NULL CHECK (puntos_maximos > 0),
    tiempo_estimado INTEGER, -- en minutos
    dificultad INTEGER CHECK (dificultad BETWEEN 1 AND 3),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL
);

CREATE TABLE pregunta (
    id BIGSERIAL PRIMARY KEY,
    actividad_id BIGINT NOT NULL REFERENCES actividad(id) ON DELETE CASCADE,
    texto_pregunta TEXT NOT NULL,
    tipo_respuesta VARCHAR(50) NOT NULL CHECK (tipo_respuesta IN ('multiple_choice', 'verdadero_falso', 'texto_libre', 'emparejamiento')),
    opciones JSONB, -- Por ejemplo: {"opciones": ["op1","op2"], "respuesta_correcta": 0}
    respuesta_correcta TEXT,
    puntuacion INTEGER NOT NULL CHECK (puntuacion > 0),
    explicacion TEXT,
    orden INTEGER NOT NULL DEFAULT 1
);

-- Progreso y resultados por actividad (respuestas por pregunta)
CREATE TABLE progreso_actividad (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    actividad_id BIGINT NOT NULL REFERENCES actividad(id) ON DELETE CASCADE,
    puntuacion FLOAT NOT NULL CHECK (puntuacion >= 0),
    fecha_completacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    intentos INTEGER DEFAULT 1,
    tiempo_completacion INTEGER, -- en segundos
    errores_cometidos INTEGER DEFAULT 0,
    respuestas JSONB,
    deleted_at TIMESTAMP WITH TIME ZONE DEFAULT NULL,
    UNIQUE(estudiante_id, actividad_id)
);

CREATE TABLE respuesta_pregunta (
    id BIGSERIAL PRIMARY KEY,
    progreso_id BIGINT NOT NULL REFERENCES progreso_actividad(id) ON DELETE CASCADE,
    pregunta_id BIGINT NOT NULL REFERENCES pregunta(id) ON DELETE CASCADE,
    respuesta_estudiante TEXT,
    correcta BOOLEAN,
    puntuacion_obtenida INTEGER,
    tiempo_respuesta INTEGER
);

-- =========================
-- SISTEMA DE NIVELES Y RECOMPENSAS
-- =========================
CREATE TABLE nivel_estudiante (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT UNIQUE NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    nivel_actual INTEGER NOT NULL DEFAULT 1 CHECK (nivel_actual >= 1),
    puntos_totales INTEGER NOT NULL DEFAULT 0 CHECK (puntos_totales >= 0),
    puntos_nivel_actual INTEGER NOT NULL DEFAULT 0,
    puntos_para_siguiente_nivel INTEGER NOT NULL DEFAULT 1000,
    lecturas_completadas INTEGER DEFAULT 0,
    actividades_completadas INTEGER DEFAULT 0,
    racha_actual INTEGER DEFAULT 0, -- días consecutivos
    racha_maxima INTEGER DEFAULT 0,
    fecha_actualizacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recompensa (
    id BIGSERIAL PRIMARY KEY,
    nombre VARCHAR(200) NOT NULL,
    descripcion TEXT,
    tipo VARCHAR(50) NOT NULL CHECK (tipo IN ('insignia', 'puntos', 'desbloqueo', 'avatar', 'trofeo')),
    puntos_requeridos INTEGER,
    nivel_requerido INTEGER,
    lectura_id BIGINT REFERENCES contenido_lectura(id) ON DELETE SET NULL,
    imagen_url VARCHAR(500),
    rareza VARCHAR(20) DEFAULT 'comun' CHECK (rareza IN ('comun', 'raro', 'epico', 'legendario')),
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE recompensa_estudiante (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    recompensa_id BIGINT NOT NULL REFERENCES recompensa(id) ON DELETE CASCADE,
    fecha_obtencion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    visto BOOLEAN DEFAULT FALSE,
    UNIQUE(estudiante_id, recompensa_id)
);

-- Misiones diarias y registro de puntos (gamificación)
CREATE TABLE mision_diaria (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    tipo_mision VARCHAR(100),
    objetivo INTEGER,
    progreso INTEGER DEFAULT 0,
    completada BOOLEAN DEFAULT FALSE,
    recompensa_puntos INTEGER DEFAULT 50,
    fecha DATE DEFAULT CURRENT_DATE
);

CREATE TABLE historial_puntos (
    id BIGSERIAL PRIMARY KEY,
    estudiante_id BIGINT NOT NULL REFERENCES estudiante(id) ON DELETE CASCADE,
    motivo VARCHAR(200),
    puntos INTEGER,
    fecha TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- SEGURIDAD Y AUDITORÍA
-- =========================
CREATE TABLE auditoria (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT REFERENCES usuario(id) ON DELETE SET NULL,
    accion VARCHAR(100) NOT NULL,
    tabla_afectada VARCHAR(100),
    registro_id BIGINT,
    datos_anteriores JSONB,
    datos_nuevos JSONB,
    ip_address INET,
    user_agent TEXT,
    fecha_evento TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Sesiones de usuario
CREATE TABLE sesion_usuario (
    id BIGSERIAL PRIMARY KEY,
    usuario_id BIGINT NOT NULL REFERENCES usuario(id) ON DELETE CASCADE,
    token_sesion VARCHAR(500) UNIQUE NOT NULL,
    fecha_inicio TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_expiracion TIMESTAMP WITH TIME ZONE NOT NULL,
    ip_address INET,
    dispositivo VARCHAR(200),
    activa BOOLEAN DEFAULT TRUE
);

-- =============================================
-- ÍNDICES
-- =============================================
CREATE INDEX idx_usuario_email ON usuario(email);
CREATE INDEX idx_usuario_activo ON usuario(activo);
CREATE INDEX idx_usuario_rol_usuario ON usuario_rol(usuario_id);
CREATE INDEX idx_docente_usuario ON docente(usuario_id);
CREATE INDEX idx_estudiante_docente ON estudiante(docente_id);
CREATE INDEX idx_estudiante_usuario ON estudiante(usuario_id);
CREATE INDEX idx_estudiante_curso_estudiante ON estudiante_curso(estudiante_id);
CREATE INDEX idx_estudiante_curso_curso ON estudiante_curso(curso_id);
CREATE INDEX idx_acceso_padre_estudiante ON acceso_padre(estudiante_id);
CREATE INDEX idx_contenido_curso ON contenido_lectura(curso_id);
CREATE INDEX idx_contenido_docente ON contenido_lectura(docente_id);
CREATE INDEX idx_contenido_categoria ON contenido_lectura(categoria_id);
CREATE INDEX idx_evaluacion_estudiante ON evaluacion_lectura(estudiante_id);
CREATE INDEX idx_evaluacion_contenido ON evaluacion_lectura(contenido_id);
CREATE INDEX idx_detalle_evaluacion ON detalle_evaluacion(evaluacion_id);
CREATE INDEX idx_error_detalle ON error_pronunciacion(detalle_evaluacion_id);
CREATE INDEX idx_ejercicio_estudiante ON ejercicio_practica(estudiante_id);
CREATE INDEX idx_actividad_contenido ON actividad(contenido_id);
CREATE INDEX idx_progreso_estudiante ON progreso_actividad(estudiante_id);
CREATE INDEX idx_nivel_estudiante_id ON nivel_estudiante(estudiante_id);
CREATE INDEX idx_recompensa_estudiante_id ON recompensa_estudiante(estudiante_id);
CREATE INDEX idx_auditoria_usuario ON auditoria(usuario_id);
CREATE INDEX idx_sesion_usuario ON sesion_usuario(usuario_id);

-- =========================
-- VISTAS ÚTILES
-- =========================
CREATE VIEW vista_estudiante_detalle AS
SELECT 
    e.id,
    u.nombre,
    u.apellido,
    u.email,
    e.fecha_nacimiento,
    e.nivel_educativo,
    ne.nivel_actual,
    ne.puntos_totales,
    ne.lecturas_completadas,
    ne.actividades_completadas,
    COUNT(DISTINCT ec.curso_id) as cursos_inscritos
FROM estudiante e
LEFT JOIN usuario u ON e.usuario_id = u.id
LEFT JOIN nivel_estudiante ne ON e.id = ne.estudiante_id
LEFT JOIN estudiante_curso ec ON e.id = ec.estudiante_id AND ec.estado = 'activo'
GROUP BY e.id, u.nombre, u.apellido, u.email, e.fecha_nacimiento, e.nivel_educativo, 
         ne.nivel_actual, ne.puntos_totales, ne.lecturas_completadas, ne.actividades_completadas;

CREATE VIEW vista_progreso_curso AS
SELECT 
    c.id as curso_id,
    c.nombre as curso_nombre,
    d.usuario_id as docente_id,
    u.nombre as docente_nombre,
    COUNT(DISTINCT ec.estudiante_id) as total_estudiantes,
    AVG(ne.nivel_actual) as nivel_promedio,
    COUNT(DISTINCT cl.id) as total_lecturas
FROM curso c
JOIN docente d ON c.docente_id = d.id
JOIN usuario u ON d.usuario_id = u.id
LEFT JOIN estudiante_curso ec ON c.id = ec.curso_id AND ec.estado = 'activo'
LEFT JOIN nivel_estudiante ne ON ec.estudiante_id = ne.estudiante_id
LEFT JOIN contenido_lectura cl ON c.id = cl.curso_id AND cl.activo = true
GROUP BY c.id, c.nombre, d.usuario_id, u.nombre;

-- =========================
-- TRIGGERS Y FUNCIONES AUXILIARES
-- =========================

-- Función para limitar padres por estudiante (máximo 2)
CREATE OR REPLACE FUNCTION verificar_limite_padres()
RETURNS TRIGGER AS $$
DECLARE
    total_padres INTEGER;
BEGIN
    SELECT COUNT(*) INTO total_padres
    FROM acceso_padre
    WHERE estudiante_id = NEW.estudiante_id;
    
    IF total_padres >= 2 THEN
        RAISE EXCEPTION 'Un estudiante no puede tener más de 2 padres/tutores asociados';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_limite_padres
    BEFORE INSERT ON acceso_padre
    FOR EACH ROW
    EXECUTE FUNCTION verificar_limite_padres();

-- Función para registrar auditoría (genérica)
CREATE OR REPLACE FUNCTION registrar_auditoria()
RETURNS TRIGGER AS $$
DECLARE
    v_usuario_id BIGINT := NULL;
BEGIN
    -- Intentamos tomar usuario de la fila si existe
    IF TG_OP = 'INSERT' THEN
        BEGIN
            INSERT INTO auditoria (usuario_id, accion, tabla_afectada, registro_id, datos_nuevos)
            VALUES (NULL, TG_OP, TG_TABLE_NAME, NEW.id, row_to_json(NEW));
        EXCEPTION WHEN OTHERS THEN
            -- Si no tiene id o falla, insertar sin usuario
            INSERT INTO auditoria (usuario_id, accion, tabla_afectada, registro_id, datos_nuevos)
            VALUES (NULL, TG_OP, TG_TABLE_NAME, NULL, NULL);
        END;
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        INSERT INTO auditoria (usuario_id, accion, tabla_afectada, registro_id, datos_anteriores, datos_nuevos)
        VALUES (NULL, TG_OP, TG_TABLE_NAME, COALESCE(NEW.id, OLD.id), row_to_json(OLD), row_to_json(NEW));
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO auditoria (usuario_id, accion, tabla_afectada, registro_id, datos_anteriores)
        VALUES (NULL, TG_OP, TG_TABLE_NAME, OLD.id, row_to_json(OLD));
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

-- NOTA: Por rendimiento, se aplicará auditoría sólo a tablas críticas (a continuación).

-- Aplicar triggers de auditoría a tablas clave
CREATE TRIGGER trg_aud_usuario
    AFTER INSERT OR UPDATE OR DELETE ON usuario
    FOR EACH ROW
    EXECUTE FUNCTION registrar_auditoria();

CREATE TRIGGER trg_aud_contenido
    AFTER INSERT OR UPDATE OR DELETE ON contenido_lectura
    FOR EACH ROW
    EXECUTE FUNCTION registrar_auditoria();

CREATE TRIGGER trg_aud_evaluacion
    AFTER INSERT OR UPDATE OR DELETE ON evaluacion_lectura
    FOR EACH ROW
    EXECUTE FUNCTION registrar_auditoria();

CREATE TRIGGER trg_aud_ejercicio
    AFTER INSERT OR UPDATE OR DELETE ON ejercicio_practica
    FOR EACH ROW
    EXECUTE FUNCTION registrar_auditoria();

-- =========================
-- DATOS INICIALES (EJEMPLO)
-- =========================

-- Categorías ejemplo
INSERT INTO categoria_lectura (nombre, descripcion, edad_minima, edad_maxima, color, icono) VALUES
('Aventuras', 'Historias emocionantes llenas de acción y descubrimientos', 7, 10, '#e74c3c', 'adventure'),
('Fantasía', 'Mundos mágicos y personajes extraordinarios', 7, 11, '#9b59b6', 'fantasy'),
('Animales', 'Historias sobre la vida animal y naturaleza', 7, 9, '#27ae60', 'animals');

-- Recompensas ejemplo
INSERT INTO recompensa (nombre, descripcion, tipo, puntos_requeridos, nivel_requerido, rareza) VALUES
('Primeros Pasos', 'Completa tu primera lectura', 'insignia', 100, 1, 'comun'),
('Lector Novato', 'Completa 5 lecturas', 'insignia', 500, 2, 'comun'),
('Fluidez Básica', 'Obtén más del 80% en pronunciación', 'insignia', 800, 3, 'raro');

-- =========================
-- VISTAS Y FUNCIONES ADICIONALES (opcional)
-- =========================

-- (Puedes agregar funciones que el backend use para recalcular puntajes y subir niveles)
-- Ejemplo: función para añadir puntos y registrar historial
CREATE OR REPLACE FUNCTION agregar_puntos_estudiante(p_estudiante_id BIGINT, p_puntos INTEGER, p_motivo TEXT)
RETURNS VOID AS $$
BEGIN
    INSERT INTO historial_puntos (estudiante_id, motivo, puntos) VALUES (p_estudiante_id, p_motivo, p_puntos);
    UPDATE nivel_estudiante
    SET puntos_totales = puntos_totales + p_puntos,
        puntos_nivel_actual = puntos_nivel_actual + p_puntos,
        fecha_actualizacion = CURRENT_TIMESTAMP
    WHERE estudiante_id = p_estudiante_id;
END;
$$ LANGUAGE plpgsql;

CREATE TABLE audio_referencia (
    id BIGSERIAL PRIMARY KEY,
    contenido_id BIGINT NOT NULL REFERENCES contenido_lectura(id) ON DELETE CASCADE,
    audio_url VARCHAR(500) NOT NULL,
    duracion INTEGER NOT NULL,
    tipo VARCHAR(20) CHECK (tipo IN ('sistema', 'docente', 'profesional')),
    transcripcion TEXT, -- texto exacto del audio
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

ALTER TABLE analisis_ia ADD COLUMN palabras_por_minuto FLOAT;
ALTER TABLE analisis_ia ADD COLUMN pausas_detectadas JSONB; -- ubicación y duración de pausas
ALTER TABLE analisis_ia ADD COLUMN entonacion_score FLOAT;
ALTER TABLE analisis_ia ADD COLUMN ritmo_score FLOAT;

CREATE TABLE audio_referencia (
    id BIGSERIAL PRIMARY KEY,
    contenido_id BIGINT NOT NULL REFERENCES contenido_lectura(id) ON DELETE CASCADE,
    audio_url VARCHAR(500) NOT NULL,
    duracion INTEGER NOT NULL,
    tipo VARCHAR(20) CHECK (tipo IN ('sistema', 'docente', 'profesional')),
    transcripcion TEXT, -- texto exacto del audio
    fecha_creacion TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE fragmento_practica (
    id BIGSERIAL PRIMARY KEY,
    ejercicio_id BIGINT NOT NULL REFERENCES ejercicio_practica(id) ON DELETE CASCADE,
    texto_fragmento TEXT NOT NULL,
    posicion_inicio INTEGER NOT NULL,
    posicion_fin INTEGER NOT NULL,
    tipo_error_asociado VARCHAR(50),
    completado BOOLEAN DEFAULT FALSE,
    mejora_lograda BOOLEAN DEFAULT FALSE
);

CREATE INDEX idx_sesion_lectura_estudiante_fase ON sesion_lectura(estudiante_id, fase);
CREATE INDEX idx_evaluacion_fecha ON evaluacion_lectura(fecha_evaluacion DESC);
CREATE INDEX idx_ejercicio_completado ON ejercicio_practica(estudiante_id, completado);