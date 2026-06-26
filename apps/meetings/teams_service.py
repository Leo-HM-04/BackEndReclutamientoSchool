"""
Microsoft Teams Integration via Microsoft Graph API.

Flujo: client_credentials (app-only) — no requiere usuario logueado en Azure.

REQUISITOS DE CONFIGURACIÓN:
1. Registrar app en https://portal.azure.com → Azure Active Directory → App registrations
2. Agregar permiso de aplicación: OnlineMeetings.ReadWrite.All
3. Conceder consentimiento de administrador
4. Crear Application Access Policy via Teams PowerShell:

   # Instalar módulo (una vez):
   Install-Module -Name MicrosoftTeams -Force

   # Conectar como admin de Teams:
   Connect-MicrosoftTeams

   # Crear la policy:
   New-CsApplicationAccessPolicy `
       -Identity "RecruitmentApp-Policy" `
       -AppIds "TU_AZURE_CLIENT_ID" `
       -Description "Recruitment system - online meetings"

   # Asignar la policy al usuario organizador (TEAMS_ORGANIZER_USER_ID):
   Grant-CsApplicationAccessPolicy `
       -PolicyName "RecruitmentApp-Policy" `
       -Identity "TU_TEAMS_ORGANIZER_USER_ID"

   # (Opcional) Asignar a todo el tenant:
   Grant-CsApplicationAccessPolicy -PolicyName "RecruitmentApp-Policy" -Global

   NOTA: Los cambios tardan hasta 30 minutos en propagarse.

Variables de entorno requeridas (.env):
  AZURE_TENANT_ID=...
  AZURE_CLIENT_ID=...
  AZURE_CLIENT_SECRET=...
  TEAMS_ORGANIZER_USER_ID=...  (Object ID o UPN del usuario M365 organizador)
"""
import logging
import time
import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# Cache simple del token (evita pedir uno nuevo en cada llamada)
_token_cache: dict = {
    'token': None,
    'expires_at': 0.0,
}

GRAPH_BASE = 'https://graph.microsoft.com/v1.0'


# ─────────────────────────────────────────────────────────────────────────────
# Auth helpers
# ─────────────────────────────────────────────────────────────────────────────

def _get_access_token() -> str:
    """Obtiene (o reutiliza desde cache) un access token para Graph API."""
    now = time.time()
    if _token_cache['token'] and _token_cache['expires_at'] > now + 60:
        return _token_cache['token']  # type: ignore[return-value]

    tenant_id = getattr(settings, 'AZURE_TENANT_ID', '')
    client_id = getattr(settings, 'AZURE_CLIENT_ID', '')
    client_secret = getattr(settings, 'AZURE_CLIENT_SECRET', '')

    if not all([tenant_id, client_id, client_secret]):
        raise TeamsNotConfiguredError(
            'Teams no configurado. Define AZURE_TENANT_ID, AZURE_CLIENT_ID y '
            'AZURE_CLIENT_SECRET en las variables de entorno.'
        )

    url = f'https://login.microsoftonline.com/{tenant_id}/oauth2/v2.0/token'
    payload = {
        'grant_type': 'client_credentials',
        'client_id': client_id,
        'client_secret': client_secret,
        'scope': 'https://graph.microsoft.com/.default',
    }

    try:
        resp = requests.post(url, data=payload, timeout=15)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        _handle_auth_error(exc)
        raise

    result = resp.json()
    _token_cache['token'] = result['access_token']
    _token_cache['expires_at'] = now + result.get('expires_in', 3600)
    return _token_cache['token']  # type: ignore[return-value]


def _headers() -> dict:
    return {
        'Authorization': f'Bearer {_get_access_token()}',
        'Content-Type': 'application/json',
    }


def _handle_auth_error(exc: requests.HTTPError) -> None:
    """Registra mensajes de error descriptivos para problemas comunes de auth."""
    try:
        body = exc.response.json()
        error_code = body.get('error', '')
        description = body.get('error_description', '')
        if error_code == 'invalid_client':
            logger.error(
                'Teams Graph API: credenciales inválidas. '
                'Verifica AZURE_CLIENT_ID y AZURE_CLIENT_SECRET. Detalle: %s', description
            )
        elif error_code == 'unauthorized_client':
            logger.error(
                'Teams Graph API: app no autorizada. '
                'Asegúrate de haber concedido consentimiento de administrador '
                'para el permiso OnlineMeetings.ReadWrite.All en Azure Portal. '
                'Detalle: %s', description
            )
    except Exception:
        pass


def _handle_graph_error(exc: requests.HTTPError, context: str) -> None:
    """Registra mensajes descriptivos para errores de Graph API."""
    try:
        body = exc.response.json()
        code = body.get('error', {}).get('code', '')
        message = body.get('error', {}).get('message', '')
        status_code = exc.response.status_code

        if status_code == 403:
            if 'application access policy' in message.lower():
                logger.error(
                    'Teams Graph API [%s]: Falta Application Access Policy. '
                    'Ejecuta en Teams PowerShell:\n'
                    '  New-CsApplicationAccessPolicy -Identity "RecruitmentApp-Policy" '
                    '-AppIds "TU_AZURE_CLIENT_ID"\n'
                    '  Grant-CsApplicationAccessPolicy -PolicyName "RecruitmentApp-Policy" '
                    '-Identity "TU_TEAMS_ORGANIZER_USER_ID"\n'
                    'Los cambios tardan hasta 30 minutos. Mensaje original: %s', context, message
                )
            else:
                logger.error(
                    'Teams Graph API [%s]: Acceso denegado (403). '
                    'Verifica permisos en Azure Portal. Código: %s. Mensaje: %s',
                    context, code, message
                )
        elif status_code == 404:
            logger.warning(
                'Teams Graph API [%s]: recurso no encontrado (404). '
                'TEAMS_ORGANIZER_USER_ID puede ser incorrecto. Código: %s. Mensaje: %s',
                context, code, message
            )
        else:
            logger.error(
                'Teams Graph API [%s]: error %s. Código: %s. Mensaje: %s',
                context, status_code, code, message
            )
    except Exception:
        logger.error('Teams Graph API [%s]: error inesperado: %s', context, exc)


# ─────────────────────────────────────────────────────────────────────────────
# Excepciones personalizadas
# ─────────────────────────────────────────────────────────────────────────────

class TeamsNotConfiguredError(Exception):
    """Teams no está configurado en las variables de entorno."""


class TeamsApiError(Exception):
    """Error al comunicarse con Graph API."""


# ─────────────────────────────────────────────────────────────────────────────
# API pública
# ─────────────────────────────────────────────────────────────────────────────

def create_teams_meeting(
    subject: str,
    start_dt,
    end_dt,
    interviewer_emails: list[str] | None = None,
    allow_recording: bool = True,
    allow_transcription: bool = True,
    external_id: str = '',
) -> dict:
    """
    Crea una reunión en Microsoft Teams via Graph API.

    Args:
        subject:              Título de la reunión.
        start_dt:             datetime con timezone (inicio).
        end_dt:               datetime con timezone (fin).
        interviewer_emails:   Lista de emails de entrevistadores (se agregan como
                              attendees en la reunión de Teams).
        allow_recording:      Activa grabación automática.
        allow_transcription:  Activa transcripción automática.
        external_id:          ID interno de la reunión (para correlación).

    Returns:
        {
            'meeting_id':      str,   # ID de Teams (para PATCH/DELETE futuro)
            'join_url':        str,   # URL completa para unirse
            'join_meeting_id': str,   # Código numérico corto (ej. '123 456 789')
            'passcode':        str,   # Código de acceso (puede ser vacío)
        }

    Raises:
        TeamsNotConfiguredError: si faltan variables de entorno.
        TeamsApiError:           si Graph API devuelve un error.
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id:
        raise TeamsNotConfiguredError(
            'Define TEAMS_ORGANIZER_USER_ID en las variables de entorno '
            '(Object ID o UPN del usuario M365 organizador).'
        )

    body: dict = {
        'subject': subject,
        'startDateTime': start_dt.isoformat(),
        'endDateTime': end_dt.isoformat(),
        # Configuración de grabación y transcripción para entrevistas
        'allowRecording': allow_recording,
        'allowTranscription': allow_transcription,
        # Control del lobby: los participantes internos entran directo
        'lobbyBypassSettings': {
            'scope': 'organization',        # Solo externos van al lobby
            'isDialInBypassEnabled': True,
        },
        # Chat de la reunión habilitado
        'allowMeetingChat': 'enabled',
        # Cualquier participante puede presentar (útil para entrevistas técnicas)
        'allowedPresenters': 'everyone',
        # Reacciones deshabilitadas (entorno profesional)
        'allowTeamworkReactions': False,
        # ID numérico de acceso, sin contraseña obligatoria
        'joinMeetingIdSettings': {
            'isPasscodeRequired': False,
        },
    }

    # Agregar entrevistadores como asistentes de la reunión de Teams
    if interviewer_emails:
        body['participants'] = {
            'attendees': [
                {
                    'identity': {
                        'user': {'mail': email}  # Graph acepta UPN/email
                    },
                    'role': 'presenter',
                    'upn': email,
                }
                for email in interviewer_emails
            ]
        }

    # externalId para correlación con el ID interno del sistema
    if external_id:
        body['externalId'] = str(external_id)

    url = f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings'
    try:
        resp = requests.post(url, headers=_headers(), json=body, timeout=20)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'create_teams_meeting')
        raise TeamsApiError(str(exc)) from exc

    data = resp.json()
    join_meeting_id_settings = data.get('joinMeetingIdSettings') or {}

    return {
        'meeting_id': data['id'],
        'join_url': data['joinWebUrl'],
        'join_meeting_id': join_meeting_id_settings.get('joinMeetingId', ''),
        'passcode': join_meeting_id_settings.get('passcode') or '',
    }


def update_teams_meeting(
    meeting_id: str,
    subject: str | None = None,
    start_dt=None,
    end_dt=None,
) -> dict:
    """
    Actualiza una reunión existente en Teams via PATCH (sin borrar y recrear).

    Args:
        meeting_id: ID de Teams de la reunión.
        subject:    Nuevo título (opcional).
        start_dt:   Nueva fecha/hora de inicio (opcional).
        end_dt:     Nueva fecha/hora de fin (opcional).

    Returns:
        {'meeting_id': str, 'join_url': str, 'join_meeting_id': str}

    Raises:
        TeamsNotConfiguredError / TeamsApiError
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id or not meeting_id:
        raise TeamsNotConfiguredError('TEAMS_ORGANIZER_USER_ID o meeting_id no definido.')

    body: dict = {}
    if subject is not None:
        body['subject'] = subject
    if start_dt is not None:
        body['startDateTime'] = start_dt.isoformat()
    if end_dt is not None:
        body['endDateTime'] = end_dt.isoformat()

    if not body:
        # Nada que actualizar — obtener datos actuales
        return get_teams_meeting(meeting_id)

    url = f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings/{meeting_id}'
    try:
        resp = requests.patch(url, headers=_headers(), json=body, timeout=20)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'update_teams_meeting')
        raise TeamsApiError(str(exc)) from exc

    data = resp.json()
    jms = data.get('joinMeetingIdSettings') or {}
    return {
        'meeting_id': data['id'],
        'join_url': data.get('joinWebUrl', ''),
        'join_meeting_id': jms.get('joinMeetingId', ''),
    }


def get_teams_meeting(meeting_id: str) -> dict:
    """
    Obtiene los datos actuales de una reunión de Teams.

    Returns:
        {'meeting_id': str, 'join_url': str, 'join_meeting_id': str}
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id or not meeting_id:
        return {}

    url = f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings/{meeting_id}'
    try:
        resp = requests.get(url, headers=_headers(), timeout=15)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'get_teams_meeting')
        return {}

    data = resp.json()
    jms = data.get('joinMeetingIdSettings') or {}
    return {
        'meeting_id': data['id'],
        'join_url': data.get('joinWebUrl', ''),
        'join_meeting_id': jms.get('joinMeetingId', ''),
    }


def delete_teams_meeting(meeting_id: str) -> bool:
    """
    Elimina una reunión de Teams.

    Returns:
        True si se eliminó exitosamente o no existía, False si hubo error.
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id or not meeting_id:
        return False

    url = f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings/{meeting_id}'
    try:
        resp = requests.delete(url, headers=_headers(), timeout=15)
        if resp.status_code == 404:
            return True  # Ya no existe — éxito
        resp.raise_for_status()
        return True  # 204 No Content
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'delete_teams_meeting')
        return False
    except Exception as exc:
        logger.warning('Teams: error inesperado al eliminar meeting %s: %s', meeting_id, exc)
        return False


def teams_is_configured() -> bool:
    """Verifica si todas las variables de entorno de Teams están definidas."""
    return all([
        getattr(settings, 'AZURE_TENANT_ID', ''),
        getattr(settings, 'AZURE_CLIENT_ID', ''),
        getattr(settings, 'AZURE_CLIENT_SECRET', ''),
        getattr(settings, 'TEAMS_ORGANIZER_USER_ID', ''),
    ])


# ─────────────────────────────────────────────────────────────────────────────
# Transcripciones de reuniones
# ─────────────────────────────────────────────────────────────────────────────

def list_meeting_transcripts(meeting_id: str) -> list[dict]:
    """
    Lista las transcripciones disponibles para una reunión de Teams.

    Requiere permiso: OnlineMeetings.Read.All (ya incluido en la app)
    Teams tarda entre 5-15 minutos post-reunión en generar el transcript.

    Args:
        meeting_id: ID de Teams de la reunión (teams_meeting_id del modelo).

    Returns:
        Lista de dicts con {'id': str, 'created_at': str, 'content_type': str}
        Lista vacía si no hay transcripciones o hay error.
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id or not meeting_id:
        logger.warning('Teams: list_meeting_transcripts requiere organizer_id y meeting_id')
        return []

    url = f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings/{meeting_id}/transcripts'
    try:
        resp = requests.get(url, headers=_headers(), timeout=15)
        resp.raise_for_status()
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'list_meeting_transcripts')
        return []
    except Exception as exc:
        logger.warning('Teams: error inesperado al listar transcripts de %s: %s', meeting_id, exc)
        return []

    data = resp.json()
    transcripts = data.get('value', [])
    result = []
    for t in transcripts:
        result.append({
            'id': t.get('id', ''),
            'created_at': t.get('createdDateTime', ''),
            'content_type': t.get('transcriptContentUrl', ''),
        })
    logger.info(
        'Teams: encontradas %d transcripciones para meeting %s',
        len(result), meeting_id
    )
    return result


def download_transcript_text(meeting_id: str, transcript_id: str) -> str:
    """
    Descarga el contenido de una transcripción y lo convierte a texto plano.

    El formato de Teams es VTT (WebVTT), que tiene este aspecto:
        WEBVTT
        00:00:05.000 --> 00:00:08.000
        <v Juan Pérez>Hola, gracias por unirse a la entrevista.

    Esta función lo convierte a texto legible:
        [Juan Pérez]: Hola, gracias por unirse a la entrevista.

    Args:
        meeting_id:    ID de Teams de la reunión.
        transcript_id: ID del transcript (de list_meeting_transcripts).

    Returns:
        Texto plano de la transcripción, o cadena vacía si hay error.
    """
    organizer_id = getattr(settings, 'TEAMS_ORGANIZER_USER_ID', '')
    if not organizer_id or not meeting_id or not transcript_id:
        return ''

    # Graph API devuelve VTT por defecto; text/plain es más limpio
    url = (
        f'{GRAPH_BASE}/users/{organizer_id}/onlineMeetings/{meeting_id}'
        f'/transcripts/{transcript_id}/content'
        '?$format=text/vtt'
    )

    # Para este endpoint necesitamos Accept: text/vtt en lugar de application/json
    headers = dict(_headers())
    headers['Accept'] = 'text/vtt'
    headers.pop('Content-Type', None)

    try:
        resp = requests.get(url, headers=headers, timeout=30)
        resp.raise_for_status()
        raw_vtt = resp.text
    except requests.HTTPError as exc:
        _handle_graph_error(exc, 'download_transcript_text')
        return ''
    except Exception as exc:
        logger.warning('Teams: error descargando transcript %s: %s', transcript_id, exc)
        return ''

    # Convertir VTT a texto plano legible
    plain_text = _vtt_to_plain_text(raw_vtt)
    logger.info(
        'Teams: transcript %s descargado (%d caracteres brutos → %d planos)',
        transcript_id, len(raw_vtt), len(plain_text)
    )
    return plain_text


def _vtt_to_plain_text(vtt_content: str) -> str:
    """
    Convierte contenido VTT de Teams a texto plano legible.

    Formato VTT de Teams:
        WEBVTT

        00:00:05.000 --> 00:00:08.500
        <v Juan Pérez>Hola, bienvenido.

        00:00:09.000 --> 00:00:12.000
        <v María García>Gracias, es un placer.

    Salida:
        [Juan Pérez]: Hola, bienvenido.
        [María García]: Gracias, es un placer.
    """
    import re as _re

    lines = vtt_content.splitlines()
    result_lines = []
    current_speaker = ''
    current_text = []

    # Regex para timestamp VTT: "00:00:05.000 --> 00:00:08.500"
    timestamp_re = _re.compile(r'^\d{2}:\d{2}:\d{2}[.,]\d{3}\s+-->\s+\d{2}:\d{2}:\d{2}[.,]\d{3}')
    # Regex para speaker tag VTT de Teams: "<v Nombre>texto"
    speaker_re = _re.compile(r'^<v ([^>]+)>(.*)')

    def flush():
        if current_speaker and current_text:
            text = ' '.join(current_text).strip()
            if text:
                result_lines.append(f'[{current_speaker}]: {text}')

    for line in lines:
        line = line.strip()

        if not line or line == 'WEBVTT' or line.startswith('NOTE') or line.isdigit():
            continue

        if timestamp_re.match(line):
            flush()
            current_text = []
            continue

        speaker_match = speaker_re.match(line)
        if speaker_match:
            speaker_name = speaker_match.group(1).strip()
            text_part = speaker_match.group(2).strip()
            if speaker_name != current_speaker:
                flush()
                current_speaker = speaker_name
                current_text = [text_part] if text_part else []
            else:
                if text_part:
                    current_text.append(text_part)
        else:
            # Línea de texto sin speaker tag — agregar al texto actual
            clean = _re.sub(r'<[^>]+>', '', line).strip()
            if clean:
                current_text.append(clean)

    flush()
    return '\n'.join(result_lines)


def fetch_meeting_transcript(meeting_id: str) -> str:
    """
    Función de alto nivel: lista transcripciones y descarga la más reciente.

    Args:
        meeting_id: ID de Teams de la reunión (teams_meeting_id del modelo).

    Returns:
        Texto plano de la transcripción, o '' si no hay transcripciones disponibles.
    """
    transcripts = list_meeting_transcripts(meeting_id)
    if not transcripts:
        logger.info('Teams: no hay transcripciones disponibles para meeting %s', meeting_id)
        return ''

    # Ordenar por fecha de creación y tomar la más reciente
    transcripts_sorted = sorted(
        transcripts,
        key=lambda t: t.get('created_at', ''),
        reverse=True,
    )
    latest = transcripts_sorted[0]
    logger.info('Teams: descargando transcript %s del meeting %s', latest['id'], meeting_id)
    return download_transcript_text(meeting_id, latest['id'])
