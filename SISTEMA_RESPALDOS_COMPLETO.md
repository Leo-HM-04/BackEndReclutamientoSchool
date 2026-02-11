# 🔐 PROMPT PARA IMPLEMENTACIÓN DE SISTEMA DE RESPALDOS CON EXPORTACIONES Y NOTIFICACIONES

## 📋 CONTEXTO DEL PROYECTO
Necesito implementar un sistema completo de respaldos de base de datos MySQL/MariaDB con capacidades avanzadas de exportación y notificaciones por correo electrónico. Esta funcionalidad **debe estar disponible únicamente para el rol de SUPERVISOR**.

---

## 🎯 FUNCIONALIDADES REQUERIDAS

### 1. MÓDULO DE RESPALDOS (BACKUPS)

#### 1.1 Tipos de Respaldos
Implementar tres tipos de respaldos:
- **Respaldos Completos (Full Backup)**: Copia total de la base de datos usando `mysqldump`
- **Respaldos Incrementales**: Solo cambios desde el último respaldo (usando binary logs)
- **Respaldos Diferenciales**: Cambios desde el último respaldo completo

#### 1.2 Características de los Respaldos
- Ejecución en segundo plano (BackgroundTasks) para no bloquear la API
- Cálculo automático de hash SHA-256 para verificación de integridad
- Almacenamiento de metadata: tamaño, duración, número de registros, timestamps
- Estados del respaldo: `iniciado`, `en_proceso`, `exitoso`, `fallido`, `verificado`
- Registro en tabla de auditoría `respaldos_log` con:
  - tipo_respaldo
  - operacion (respaldo/restauracion)
  - archivo_nombre y archivo_path
  - tamano_bytes
  - hash_verificacion
  - estado
  - id_ejecutado_por
  - fecha_inicio y fecha_fin
  - observaciones
  - error_mensaje
  - registros_respaldados

#### 1.3 Operaciones de Respaldos
- **Crear Respaldo**: POST `/api/respaldos`
- **Listar Respaldos**: GET `/api/respaldos` con paginación y filtros por:
  - tipo (completo/incremental/diferencial)
  - estado
  - rango de fechas
- **Ver Detalle**: GET `/api/respaldos/{id}`
- **Descargar Archivo**: GET `/api/respaldos/{id}/download` (retorna FileResponse)
- **Verificar Integridad**: POST `/api/respaldos/{id}/verificar` (compara hashes)
- **Eliminar Respaldo**: DELETE `/api/respaldos/{id}` (archivo y registro)
- **Restaurar Base de Datos**: POST `/api/respaldos/restaurar` con confirmación obligatoria

#### 1.4 Estadísticas de Respaldos
Endpoint GET `/api/respaldos/estadisticas/resumen` que retorne:
- Conteo de respaldos por estado
- Conteo de respaldos por tipo
- Espacio total ocupado por respaldos
- Información del último respaldo exitoso
- Espacio en disco (total, usado, libre, porcentaje)
- Directorio de respaldos configurado

---

### 2. SISTEMA DE EXPORTACIÓN DE RESPALDOS

#### 2.1 Formato DUMP SQL (ya implementado)
- Archivo `.sql` con el dump completo de la base de datos
- Incluir: routines, triggers, events, complete-insert
- Opciones: `--single-transaction`, `--add-drop-database`

#### 2.2 Exportación a EXCEL (.xlsx)
Endpoint: POST `/api/respaldos/{id}/exportar/excel`

**Estructura del Excel:**
- **Hoja 1 "Resumen"**: Metadatos del respaldo
  - Tipo de respaldo
  - Fecha y hora
  - Tamaño del archivo
  - Hash de verificación
  - Usuario que lo ejecutó
  - Estado
  - Duración
  - Registros respaldados

- **Hojas adicionales** (una por cada tabla principal):
  - Usuarios
  - Solicitudes de Pago
  - Pagos
  - Aprobaciones
  - Catálogos (tipos de pago, bancos, etc.)
  - Log de Auditoría (últimos 1000 registros)

**Formato:**
- Headers con estilo (negrita, color de fondo)
- Autoajuste de columnas
- Filtros automáticos en cada hoja
- Formato de fechas: YYYY-MM-DD HH:MM:SS
- Formato de montos: $#,##0.00

**Librerías sugeridas:**
- Python: `openpyxl` o `xlsxwriter`
- Node.js: `xlsx` o `exceljs`

#### 2.3 Exportación a PDF
Endpoint: POST `/api/respaldos/{id}/exportar/pdf`

**Contenido del PDF:**
1. **Portada:**
   - Logo del sistema
   - Título: "Reporte de Respaldo de Base de Datos"
   - Fecha y hora de generación
   - Información del supervisor que lo generó

2. **Sección de Información General:**
   - Tipo de respaldo
   - Estado
   - Fecha de ejecución
   - Duración
   - Tamaño del archivo
   - Hash de verificación
   - Registros respaldados

3. **Sección de Estadísticas:**
   - Tablas incluidas en el respaldo
   - Número de registros por tabla
   - Espacio ocupado

4. **Sección de Validación:**
   - Resultado de verificación de integridad
   - Firma digital (hash)

**Formato:**
- Diseño profesional con headers y footers
- Numeración de páginas
- Tabla de contenidos
- Gráficos de estadísticas (opcional)

**Librerías sugeridas:**
- Python: `reportlab` o `fpdf2`
- Node.js: `pdfkit` o `puppeteer`

---

### 3. SISTEMA DE NOTIFICACIONES POR EMAIL

#### 3.1 Configuración de Email
Variables de entorno requeridas:
```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=tu_correo@gmail.com
SMTP_PASSWORD=tu_password_app
SMTP_FROM_EMAIL=sistema@tudominio.com
SMTP_FROM_NAME=Sistema de Respaldos
```

#### 3.2 Eventos que Disparan Emails

**A. Respaldo Exitoso**
- Destinatario: leo.bechapra@gmail.com + supervisor que lo ejecutó
- Asunto: "✅ Respaldo Completado Exitosamente - [FECHA]"
- Contenido HTML:
  - Estado del respaldo
  - Tipo de respaldo
  - Tamaño del archivo
  - Duración
  - Hash de verificación
  - Botón para descargar (link al sistema)
  - Estadísticas generales

**B. Respaldo Fallido**
- Destinatario: leo.bechapra@gmail.com + supervisor que lo ejecutó + administradores
- Asunto: "❌ Error en Respaldo - [FECHA] - ATENCIÓN REQUERIDA"
- Contenido HTML:
  - Tipo de respaldo que falló
  - Mensaje de error detallado
  - Stack trace (si está disponible)
  - Hora del fallo
  - Recomendaciones de acción

**C. Restauración Exitosa**
- Destinatario: leo.bechapra@gmail.com + todos los administradores
- Asunto: "⚠️ Base de Datos Restaurada - [FECHA]"
- Contenido HTML:
  - Usuario que ejecutó la restauración
  - ID del respaldo utilizado
  - Fecha del respaldo original
  - Hora de restauración
  - Advertencia sobre datos sobrescritos

**D. Espacio de Disco Bajo**
- Destinatario: leo.bechapra@gmail.com + administradores
- Asunto: "⚠️ Advertencia: Espacio de Disco Bajo para Respaldos"
- Contenido HTML:
  - Espacio disponible actual
  - Espacio usado por respaldos
  - Porcentaje de uso
  - Recomendación de limpiar respaldos antiguos

**E. Reporte Semanal/Mensual**
- Destinatario: leo.bechapra@gmail.com
- Asunto: "📊 Reporte de Respaldos - [PERÍODO]"
- Contenido HTML:
  - Resumen de respaldos realizados
  - Respaldos exitosos vs fallidos
  - Espacio total ocupado
  - Gráficos de estadísticas
  - Último respaldo exitoso
  - Archivos adjuntos: Excel con estadísticas detalladas

#### 3.3 Plantillas de Email
Crear templates HTML profesionales con:
- Logo del sistema
- Diseño responsive
- Colores corporativos
- Botones de acción (CTAs)
- Footer con información de contacto
- Links directos al dashboard

**Librerías sugeridas:**
- Python: `python-multipart`, `email.mime`, `smtplib`, `jinja2` para templates
- Node.js: `nodemailer`, `handlebars` para templates

---

### 4. SCRIPTS AUTOMATIZADOS

#### 4.1 Script de Respaldo Automático (`backup.py`)
**Funcionalidad:**
- Ejecutar respaldos programados vía cron/scheduler
- Soportar tipos: full, incremental, differential
- Compresión automática con gzip
- Rotación automática de respaldos antiguos:
  - Respaldos completos: retener 30 días
  - Respaldos incrementales: retener 7 días
  - Respaldos diferenciales: retener 14 días
- Logging detallado
- Envío de notificación por email al completar

**Uso:**
```bash
python backup.py --type full --notify
python backup.py --type incremental
python backup.py --type differential --retention-days 20
```

#### 4.2 Script de Restauración (`restore.py`)
**Funcionalidad:**
- Listar respaldos disponibles
- Verificar integridad antes de restaurar
- Restaurar desde respaldo completo
- Aplicar respaldos incrementales/diferenciales
- Restauración punto en el tiempo (PITR)
- Confirmación obligatoria antes de ejecutar

**Uso:**
```bash
python restore.py --list
python restore.py --restore backup_20260209_120000.sql.gz
python restore.py --verify backup_20260209_120000.sql.gz
python restore.py --pitr "2026-02-09 12:00:00"
```

#### 4.3 Configuración de Cron/Tareas Programadas
```bash
# Respaldo completo diario a las 2:00 AM
0 2 * * * /usr/bin/python3 /app/scripts/backup.py --type full --notify

# Respaldo incremental cada 4 horas
0 */4 * * * /usr/bin/python3 /app/scripts/backup.py --type incremental

# Respaldo diferencial cada 6 horas
0 */6 * * * /usr/bin/python3 /app/scripts/backup.py --type differential

# Limpieza de respaldos antiguos semanalmente
0 3 * * 0 /usr/bin/python3 /app/scripts/cleanup_backups.py --notify
```

---

### 5. CONFIGURACIÓN DE BASE DE DATOS

#### 5.1 Tabla de Respaldos
```sql
CREATE TABLE respaldos_log (
    id_respaldo INT AUTO_INCREMENT PRIMARY KEY,
    tipo_respaldo ENUM('completo', 'incremental', 'diferencial') NOT NULL,
    operacion ENUM('respaldo', 'restauracion') NOT NULL,
    archivo_path VARCHAR(500) NOT NULL,
    archivo_nombre VARCHAR(255) NOT NULL,
    tamano_bytes BIGINT DEFAULT 0,
    hash_verificacion VARCHAR(64),
    estado ENUM('iniciado', 'en_proceso', 'exitoso', 'fallido', 'verificado') DEFAULT 'iniciado',
    id_ejecutado_por INT NOT NULL,
    fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_fin TIMESTAMP NULL,
    registros_respaldados INT NULL,
    observaciones TEXT,
    error_mensaje TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (id_ejecutado_por) REFERENCES usuarios(id_usuario),
    INDEX idx_tipo_fecha (tipo_respaldo, fecha_inicio),
    INDEX idx_estado (estado),
    INDEX idx_ejecutado_por (id_ejecutado_por)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
```

#### 5.2 Configuración de Binary Logs (my.cnf)
```ini
[mysqld]
# Habilitar binary logging para incrementales
log_bin = mysql-bin
binlog_format = ROW
binlog_row_image = FULL
server-id = 1

# Retención y tamaño
expire_logs_days = 7
max_binlog_size = 100M

# Seguridad y verificación
sync_binlog = 1
innodb_flush_log_at_trx_commit = 1
binlog_checksum = CRC32
master_verify_checksum = ON
```

#### 5.3 Eventos Automáticos
```sql
-- Limpieza automática de logs de auditoría antiguos (365 días)
CREATE EVENT evt_limpiar_logs_auditoria
ON SCHEDULE EVERY 1 WEEK
STARTS CURRENT_TIMESTAMP + INTERVAL 1 DAY
DO
BEGIN
    DELETE FROM log_auditoria 
    WHERE created_at < DATE_SUB(CURRENT_DATE, INTERVAL 365 DAY);
END;

-- Notificación de espacio bajo
CREATE EVENT evt_verificar_espacio_respaldos
ON SCHEDULE EVERY 1 DAY
DO
BEGIN
    -- Lógica para verificar espacio y notificar
END;
```

---

### 6. CONTROL DE ACCESO Y PERMISOS

**IMPORTANTE:** Todas las funcionalidades de respaldos **SOLO** deben estar disponibles para usuarios con el rol de **SUPERVISOR**.

#### 6.1 Middleware/Dependency de Autorización
```python
# Python/FastAPI
async def require_supervisor(
    current_user: Usuario = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Verifica que el usuario tenga rol de supervisor."""
    if current_user.rol.nombre not in ['Supervisor', 'Administrador']:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Solo los supervisores pueden acceder a esta funcionalidad"
        )
    return current_user
```

#### 6.2 Aplicar a Todos los Endpoints
Todos los endpoints de respaldos deben usar:
```python
@router.post("/respaldos")
async def crear_respaldo(
    current_user: Usuario = Depends(require_supervisor),
    # ... resto de parámetros
):
    # ...
```

#### 6.3 Frontend - Menú del Dashboard
Solo mostrar la opción "Respaldos" en el menú de navegación si:
```javascript
// React/Next.js
{user?.rol === 'Supervisor' || user?.rol === 'Administrador' ? (
  <MenuItem href="/dashboard/respaldos">
    <DatabaseIcon /> Respaldos
  </MenuItem>
) : null}
```

---

### 7. FRONTEND - PÁGINA DE RESPALDOS

#### 7.1 Vista Principal (/dashboard/respaldos)
**Componentes:**
- **Botón "Nuevo Respaldo"**: Abre modal para crear respaldo
- **Selector de Tipo**: Completo/Incremental/Diferencial
- **Tabla de Respaldos** con columnas:
  - ID
  - Tipo
  - Estado (con badge de color)
  - Fecha
  - Tamaño
  - Duración
  - Usuario
  - Acciones (Ver, Descargar, Verificar, Exportar, Eliminar)
- **Filtros:**
  - Por tipo de respaldo
  - Por estado
  - Por rango de fechas
  - Búsqueda por nombre de archivo
- **Paginación**
- **Card de Estadísticas:**
  - Total de respaldos
  - Respaldos exitosos
  - Espacio ocupado
  - Último respaldo
  - Espacio en disco

#### 7.2 Modal de Crear Respaldo
Campos:
- Tipo de respaldo (radio buttons)
- Observaciones (textarea opcional)
- Checkbox de "Enviar notificación por email"
- Botón "Crear Respaldo"
- Indicador de progreso cuando está en proceso

#### 7.3 Modal de Detalle de Respaldo
Mostrar:
- Toda la metadata del respaldo
- Estado de verificación
- Opciones de exportación:
  - Botón "Exportar a Excel"
  - Botón "Exportar a PDF"
  - Botón "Descargar Dump SQL"
- Botón "Enviar por Email"
- Historial de operaciones (si se ha verificado, descargado, etc.)

#### 7.4 Confirmación de Restauración
Modal con:
- Advertencia grande y clara
- Detalles del respaldo a restaurar
- Checkbox "Entiendo que esto sobrescribirá todos los datos actuales"
- Input para escribir "CONFIRMAR" como doble verificación
- Botón "Restaurar" (solo habilitado si se cumplen las condiciones)

---

### 8. SEGURIDAD Y MEJORES PRÁCTICAS

#### 8.1 Seguridad
- ✅ Autenticación JWT requerida en todos los endpoints
- ✅ Autorización por rol (solo Supervisor)
- ✅ Validación de inputs con Pydantic/Zod
- ✅ Rate limiting en endpoints de respaldo (máximo 1 respaldo cada 5 minutos)
- ✅ Validación de integridad con SHA-256
- ✅ Logs detallados de todas las operaciones
- ✅ Encriptación de credenciales de base de datos
- ✅ Sanitización de rutas de archivos para prevenir path traversal
- ✅ Tokens de confirmación para operaciones críticas (restauración)

#### 8.2 Mejores Prácticas
- 📁 Almacenar respaldos fuera del directorio de la aplicación
- 🔄 Implementar rotación automática de respaldos
- 📊 Monitorear espacio en disco
- ⏱️ Programar respaldos en horarios de baja actividad
- 🧪 Probar restauraciones periódicamente
- 📧 Mantener registro de todas las notificaciones enviadas
- 🔐 Usar contraseñas de aplicación para Gmail (no la contraseña normal)
- 💾 Considerar almacenamiento en la nube (S3, Google Cloud Storage)
- 📈 Implementar métricas y alertas de monitoreo

#### 8.3 Manejo de Errores
- Capturar y registrar todos los errores
- Reintentos automáticos para operaciones de red (emails)
- Mensajes de error claros para el usuario
- Rollback automático en caso de fallo de restauración
- Notificaciones inmediatas de fallos críticos

---

### 9. CONFIGURACIÓN DEL PROYECTO

#### 9.1 Dependencias Necesarias

**Backend Python:**
```txt
fastapi
uvicorn
sqlalchemy
pymysql
python-multipart
openpyxl  # Para Excel
reportlab  # Para PDF
python-dotenv
pydantic
jinja2  # Para templates de email
aiosmtplib  # Para email asíncrono
```

**Backend Node.js:**
```json
{
  "dependencies": {
    "express": "^4.18.0",
    "mysql2": "^3.0.0",
    "xlsx": "^0.18.0",
    "pdfkit": "^0.13.0",
    "nodemailer": "^6.9.0",
    "handlebars": "^4.7.0",
    "dotenv": "^16.0.0"
  }
}
```

#### 9.2 Estructura de Directorios
```
proyecto/
├── backend/
│   ├── app/
│   │   ├── routers/
│   │   │   └── respaldos.py
│   │   ├── services/
│   │   │   ├── backup_service.py
│   │   │   ├── export_service.py
│   │   │   └── email_service.py
│   │   ├── templates/
│   │   │   └── email/
│   │   │       ├── backup_success.html
│   │   │       ├── backup_failed.html
│   │   │       └── backup_report.html
│   │   └── models/
│   │       └── respaldo.py
│   └── scripts/
│       ├── backup.py
│       ├── restore.py
│       └── cleanup_backups.py
├── frontend/
│   └── src/
│       └── app/
│           └── dashboard/
│               └── respaldos/
│                   ├── page.tsx
│                   └── components/
│                       ├── BackupList.tsx
│                       ├── BackupStats.tsx
│                       ├── CreateBackupModal.tsx
│                       └── RestoreConfirmModal.tsx
└── backups/  # Directorio de respaldos (fuera de Git)
    ├── full/
    ├── incremental/
    ├── differential/
    └── exports/
```

---

### 10. TESTING

#### 10.1 Tests Unitarios
- Test de creación de respaldos
- Test de cálculo de hash
- Test de generación de Excel
- Test de generación de PDF
- Test de envío de emails (con mock)
- Test de verificación de integridad
- Test de autorización por rol

#### 10.2 Tests de Integración
- Test de flujo completo: crear → verificar → descargar
- Test de restauración
- Test de exportación a todos los formatos
- Test de notificaciones end-to-end

---

### 11. DOCUMENTACIÓN

#### 11.1 README del Módulo
Incluir:
- Descripción general
- Requisitos y dependencias
- Configuración de variables de entorno
- Instrucciones de uso
- Ejemplos de comandos
- Troubleshooting común

#### 11.2 API Documentation (OpenAPI/Swagger)
- Documentar todos los endpoints
- Incluir ejemplos de request/response
- Especificar códigos de error
- Detallar permisos requeridos

---

## 📧 CONFIGURACIÓN ESPECÍFICA DE EMAIL

**Correo destino principal:** leo.bechapra@gmail.com

**Configuración Gmail:**
1. Crear "Contraseña de Aplicación" en la cuenta de Google
2. Usar SMTP de Gmail:
   - Host: smtp.gmail.com
   - Port: 587 (STARTTLS)
   - Autenticación: SI
3. Variables de entorno:
```env
EMAIL_DESTINATARIO_PRINCIPAL=leo.bechapra@gmail.com
EMAIL_COPIAS_ADMINISTRADORES=admin1@example.com,admin2@example.com
EMAIL_ENABLE_NOTIFICATIONS=true
```

---

## 🎨 DISEÑO Y UX

### Colores Sugeridos para Estados:
- ✅ Exitoso: Verde (#10B981)
- ⚠️ En proceso: Amarillo (#F59E0B)
- ❌ Fallido: Rojo (#EF4444)
- 🔍 Verificado: Azul (#3B82F6)
- ⏸️ Pendiente: Gris (#6B7280)

### Iconos Sugeridos:
- 💾 Respaldo Completo
- 📊 Respaldo Incremental
- 📈 Respaldo Diferencial
- 📥 Descargar
- 📤 Exportar
- ✉️ Enviar Email
- 🔄 Restaurar
- 🗑️ Eliminar

---

## ✅ CHECKLIST DE IMPLEMENTACIÓN

### Backend:
- [ ] Crear modelo/entidad RespaldoLog
- [ ] Implementar router de respaldos con todos los endpoints
- [ ] Crear servicio de backup con mysqldump
- [ ] Implementar verificación de integridad (SHA-256)
- [ ] Crear servicio de exportación a Excel
- [ ] Crear servicio de exportación a PDF
- [ ] Implementar servicio de email con templates HTML
- [ ] Crear scripts automatizados (backup.py, restore.py)
- [ ] Configurar tareas programadas (cron/scheduler)
- [ ] Implementar middleware de autorización para Supervisor
- [ ] Crear endpoint de estadísticas
- [ ] Implementar rate limiting
- [ ] Agregar logs detallados

### Frontend:
- [ ] Crear página /dashboard/respaldos
- [ ] Implementar tabla de respaldos con filtros y paginación
- [ ] Crear card de estadísticas
- [ ] Implementar modal de creación de respaldo
- [ ] Crear modal de detalle con opciones de exportación
- [ ] Implementar modal de confirmación de restauración
- [ ] Agregar indicadores de progreso
- [ ] Implementar descarga de archivos
- [ ] Agregar validación de permisos (solo mostrar a Supervisor)
- [ ] Implementar notificaciones toast para feedback

### Base de Datos:
- [ ] Crear tabla respaldos_log
- [ ] Configurar binary logs en MySQL
- [ ] Crear eventos automáticos
- [ ] Crear índices necesarios
- [ ] Configurar usuario de backup con permisos limitados

### Seguridad:
- [ ] Validar todos los inputs
- [ ] Implementar rate limiting
- [ ] Sanitizar rutas de archivos
- [ ] Encriptar credenciales sensibles
- [ ] Implementar logs de auditoría
- [ ] Validar permisos en cada endpoint

### Testing:
- [ ] Tests unitarios de servicios
- [ ] Tests de integración de API
- [ ] Tests de generación de Excel/PDF
- [ ] Tests de envío de emails
- [ ] Tests de autorización

### Documentación:
- [ ] README del módulo
- [ ] Documentación de API (Swagger)
- [ ] Guía de configuración
- [ ] Troubleshooting guide

---

## 🚀 PRIORIDAD DE IMPLEMENTACIÓN

**Fase 1 (Core - Prioritario):**
1. Crear tabla respaldos_log
2. Implementar endpoints básicos de respaldos
3. Implementar creación de respaldo completo
4. Implementar descarga de respaldos
5. Implementar autorización por rol Supervisor

**Fase 2 (Exportación):**
6. Implementar exportación a Excel
7. Implementar exportación a PDF
8. Crear interfaz de exportación en frontend

**Fase 3 (Notificaciones):**
9. Configurar servicio de email
10. Crear templates HTML para emails
11. Implementar notificaciones automáticas
12. Implementar reporte semanal/mensual

**Fase 4 (Avanzado):**
13. Implementar respaldos incrementales
14. Implementar respaldos diferenciales
15. Crear scripts automatizados
16. Configurar tareas programadas
17. Implementar restauración

**Fase 5 (Optimización):**
18. Implementar rotación automática
19. Agregar monitoreo de espacio en disco
20. Optimizar rendimiento
21. Implementar almacenamiento en la nube (opcional)

---

## 📞 CONTACTO Y NOTIFICACIONES

**Email principal para notificaciones:** leo.bechapra@gmail.com

**Tipos de notificaciones a enviar:**
- ✅ Respaldos exitosos (diario)
- ❌ Respaldos fallidos (inmediato)
- ⚠️ Alertas de espacio bajo (inmediato)
- 📊 Reporte semanal de respaldos (cada lunes)
- 🔄 Confirmación de restauraciones (inmediato)

---

## 💡 NOTAS ADICIONALES

- Considerar implementar compresión gzip para respaldos grandes
- Evaluar almacenamiento en cloud (AWS S3, Google Cloud Storage) para respaldos críticos
- Implementar retención automática según tipo de respaldo
- Considerar encriptación de respaldos sensibles
- Documentar procedimiento de recuperación ante desastres
- Establecer RPO (Recovery Point Objective) y RTO (Recovery Time Objective)
- Realizar pruebas de restauración periódicas
- Mantener al menos 3 copias de respaldos críticos (regla 3-2-1)

---

## 🎯 RESULTADO ESPERADO

Al finalizar la implementación, el sistema debe:
1. ✅ Permitir a supervisores crear respaldos completos/incrementales/diferenciales
2. ✅ Descargar respaldos en formato SQL dump
3. ✅ Exportar información de respaldos a Excel con múltiples hojas
4. ✅ Generar reportes PDF profesionales de respaldos
5. ✅ Enviar notificaciones automáticas a leo.bechapra@gmail.com
6. ✅ Verificar integridad de respaldos con hash SHA-256
7. ✅ Restaurar base de datos con confirmación de seguridad
8. ✅ Mostrar estadísticas y métricas de respaldos
9. ✅ Ejecutar respaldos automatizados vía scripts programados
10. ✅ Gestionar rotación y limpieza de respaldos antiguos
11. ✅ Restringir todas las funcionalidades solo a rol Supervisor

---

## 📝 EJEMPLO DE CÓDIGO BASE

### Ejemplo de Endpoint de Exportación a Excel (Python/FastAPI)

```python
from fastapi import APIRouter, Depends, HTTPException
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from fastapi.responses import FileResponse
import tempfile
from datetime import datetime

@router.get("/{id_respaldo}/exportar/excel")
async def exportar_respaldo_excel(
    id_respaldo: int,
    current_user: Usuario = Depends(require_supervisor),
    db: Session = Depends(get_db)
):
    """Exportar información del respaldo a Excel."""
    respaldo = db.query(RespaldoLog).filter(
        RespaldoLog.id_respaldo == id_respaldo
    ).first()
    
    if not respaldo:
        raise HTTPException(status_code=404, detail="Respaldo no encontrado")
    
    # Crear workbook
    wb = Workbook()
    
    # Hoja 1: Resumen
    ws = wb.active
    ws.title = "Resumen"
    
    # Estilo de header
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)
    
    # Datos del resumen
    headers = ["Campo", "Valor"]
    ws.append(headers)
    
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center")
    
    datos = [
        ["ID Respaldo", respaldo.id_respaldo],
        ["Tipo", respaldo.tipo_respaldo],
        ["Estado", respaldo.estado],
        ["Fecha Inicio", respaldo.fecha_inicio.strftime("%Y-%m-%d %H:%M:%S")],
        ["Fecha Fin", respaldo.fecha_fin.strftime("%Y-%m-%d %H:%M:%S") if respaldo.fecha_fin else "N/A"],
        ["Tamaño (MB)", round(respaldo.tamano_bytes / (1024*1024), 2)],
        ["Hash", respaldo.hash_verificacion],
        ["Registros", respaldo.registros_respaldados],
        ["Usuario", respaldo.ejecutado_por.nombre_completo if respaldo.ejecutado_por else "N/A"]
    ]
    
    for row in datos:
        ws.append(row)
    
    # Autoajustar columnas
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[column_letter].width = max_length + 2
    
    # Hoja 2: Usuarios (ejemplo)
    ws_usuarios = wb.create_sheet("Usuarios")
    usuarios = db.query(Usuario).all()
    
    ws_usuarios.append(["ID", "Nombre Completo", "Email", "Rol", "Estado", "Fecha Creación"])
    for cell in ws_usuarios[1]:
        cell.fill = header_fill
        cell.font = header_font
    
    for usuario in usuarios:
        ws_usuarios.append([
            usuario.id_usuario,
            usuario.nombre_completo,
            usuario.email,
            usuario.rol.nombre if usuario.rol else "N/A",
            usuario.estado,
            usuario.created_at.strftime("%Y-%m-%d %H:%M:%S") if usuario.created_at else "N/A"
        ])
    
    # Guardar en archivo temporal
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx")
    wb.save(temp_file.name)
    temp_file.close()
    
    # Retornar archivo
    filename = f"respaldo_{respaldo.id_respaldo}_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
    
    return FileResponse(
        path=temp_file.name,
        filename=filename,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
```

### Ejemplo de Servicio de Email (Python)

```python
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from jinja2 import Template

class EmailService:
    def __init__(self, smtp_host, smtp_port, smtp_user, smtp_password):
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_user = smtp_user
        self.smtp_password = smtp_password
    
    def enviar_respaldo_exitoso(self, respaldo, usuario_email):
        """Enviar notificación de respaldo exitoso."""
        
        # Template HTML
        html_template = """
        <!DOCTYPE html>
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background-color: #10B981; color: white; padding: 20px; text-align: center; }
                .content { background-color: #f9f9f9; padding: 20px; }
                .info-table { width: 100%; border-collapse: collapse; }
                .info-table td { padding: 10px; border-bottom: 1px solid #ddd; }
                .info-table td:first-child { font-weight: bold; width: 40%; }
                .button { background-color: #3B82F6; color: white; padding: 12px 24px; 
                         text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 20px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✅ Respaldo Completado Exitosamente</h1>
                </div>
                <div class="content">
                    <p>El respaldo de la base de datos se ha completado exitosamente.</p>
                    
                    <table class="info-table">
                        <tr>
                            <td>Tipo de Respaldo:</td>
                            <td>{{ tipo }}</td>
                        </tr>
                        <tr>
                            <td>Fecha:</td>
                            <td>{{ fecha }}</td>
                        </tr>
                        <tr>
                            <td>Tamaño:</td>
                            <td>{{ tamano }} MB</td>
                        </tr>
                        <tr>
                            <td>Duración:</td>
                            <td>{{ duracion }} segundos</td>
                        </tr>
                        <tr>
                            <td>Registros:</td>
                            <td>{{ registros }}</td>
                        </tr>
                        <tr>
                            <td>Hash:</td>
                            <td><code>{{ hash }}</code></td>
                        </tr>
                    </table>
                    
                    <center>
                        <a href="{{ dashboard_url }}" class="button">Ver en Dashboard</a>
                    </center>
                </div>
            </div>
        </body>
        </html>
        """
        
        template = Template(html_template)
        html_content = template.render(
            tipo=respaldo.tipo_respaldo.title(),
            fecha=respaldo.fecha_inicio.strftime("%Y-%m-%d %H:%M:%S"),
            tamano=round(respaldo.tamano_bytes / (1024*1024), 2),
            duracion=int((respaldo.fecha_fin - respaldo.fecha_inicio).total_seconds()),
            registros=respaldo.registros_respaldados or 0,
            hash=respaldo.hash_verificacion[:16] + "...",
            dashboard_url="https://tusistema.com/dashboard/respaldos"
        )
        
        # Crear mensaje
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"✅ Respaldo Completado - {respaldo.fecha_inicio.strftime('%Y-%m-%d')}"
        msg['From'] = self.smtp_user
        msg['To'] = f"leo.bechapra@gmail.com, {usuario_email}"
        
        msg.attach(MIMEText(html_content, 'html'))
        
        # Enviar
        try:
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)
            return True
        except Exception as e:
            print(f"Error enviando email: {e}")
            return False
```

---

**¡Este es el prompt definitivo completo! Usa este archivo para implementar el sistema de respaldos en cualquier proyecto.** 🚀
