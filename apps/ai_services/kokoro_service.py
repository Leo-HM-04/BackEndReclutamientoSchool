import hashlib
import io
import logging
import os
import re
import threading
import wave
from pathlib import Path
from typing import Any

import requests
from django.conf import settings

from apps.interviews.gemini_questions import _repair_interview_text

logger = logging.getLogger(__name__)

KOKORO_MODEL_URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx'
KOKORO_VOICES_URL = 'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin'


DEFAULT_VOICE_CATALOG: dict[str, dict[str, Any]] = {
    'ef_dora': {
        'label': 'Dora',
        'locale': 'es',
        'style': 'femenina',
        'recommended': True,
    },
    'em_alex': {
        'label': 'Alex',
        'locale': 'es',
        'style': 'masculina',
    },
    'em_santa': {
        'label': 'Santa',
        'locale': 'es',
        'style': 'masculina',
    },
}


_RUNTIME_LOCK = threading.Lock()
_RUNTIME: dict[str, Any] | None = None


def _get_allowed_voice_ids() -> list[str]:
    configured = [voice for voice in getattr(settings, 'KOKORO_AVAILABLE_VOICES', []) if voice]
    if configured:
        return configured
    return list(DEFAULT_VOICE_CATALOG)


def list_voice_options() -> list[dict[str, Any]]:
    default_voice_id = getattr(settings, 'KOKORO_VOICE_ID', 'ef_dora')
    options: list[dict[str, Any]] = []
    for voice_id in _get_allowed_voice_ids():
        meta = DEFAULT_VOICE_CATALOG.get(voice_id, {})
        options.append({
            'id': voice_id,
            'label': meta.get('label', voice_id),
            'locale': meta.get('locale', 'es'),
            'region': meta.get('region', ''),
            'quality': meta.get('quality', ''),
            'style': meta.get('style', ''),
            'recommended': bool(meta.get('recommended', False)),
            'is_default': voice_id == default_voice_id,
            'provider': 'kokoro',
        })
    return options


def resolve_voice_id(requested_voice_id: str | None = None) -> str:
    allowed_voice_ids = _get_allowed_voice_ids()
    default_voice_id = getattr(settings, 'KOKORO_VOICE_ID', 'ef_dora')
    voice_id = (requested_voice_id or default_voice_id or '').strip()

    if not voice_id:
        raise ValueError('No hay una voz Kokoro configurada.')
    if voice_id not in allowed_voice_ids:
        raise ValueError(f'La voz solicitada no esta permitida: {voice_id}')

    return voice_id


def _prepare_tts_text(text: str) -> str:
    prepared = _repair_interview_text(str(text or '').strip())
    prepared = prepared.replace('\r', ' ').replace('\n', '. ')
    prepared = re.sub(r'\s+', ' ', prepared)
    prepared = re.sub(r'\s+([,.;:!?])', r'\1', prepared)
    prepared = re.sub(r'([:;])\s*', ', ', prepared)
    prepared = re.sub(r'\.\.\.+', '...', prepared)
    prepared = prepared.strip(' ,')
    if prepared and prepared[-1] not in '.!?':
        prepared = f'{prepared}.'
    return prepared


def _get_synthesis_options(voice_id: str) -> dict[str, float | bool]:
    voice_meta = DEFAULT_VOICE_CATALOG.get(voice_id, {})
    speed = float(voice_meta.get('speed', getattr(settings, 'KOKORO_SPEED', 0.95)))
    if speed < 0.5 or speed > 2.0:
        raise ValueError('Kokoro requiere una velocidad entre 0.5 y 2.0.')

    return {
        'speed': speed,
        'trim': bool(voice_meta.get('trim', getattr(settings, 'KOKORO_TRIM_SILENCE', True))),
    }


def _download_file(url: str, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp_path = destination.with_suffix(destination.suffix + '.tmp')
    response = requests.get(url, stream=True, timeout=(10, 180))
    response.raise_for_status()

    with temp_path.open('wb') as temp_file:
        for chunk in response.iter_content(chunk_size=8192):
            if chunk:
                temp_file.write(chunk)

    temp_path.replace(destination)


def ensure_model_files(download_root: Path) -> tuple[Path, Path]:
    download_root.mkdir(parents=True, exist_ok=True)
    model_path = download_root / getattr(settings, 'KOKORO_MODEL_FILENAME', 'kokoro-v1.0.onnx')
    voices_path = download_root / getattr(settings, 'KOKORO_VOICES_FILENAME', 'voices-v1.0.bin')
    files_to_fetch = [
        (model_path, getattr(settings, 'KOKORO_MODEL_URL', KOKORO_MODEL_URL)),
        (voices_path, getattr(settings, 'KOKORO_VOICES_URL', KOKORO_VOICES_URL)),
    ]

    for destination, url in files_to_fetch:
        if destination.exists():
            continue
        logger.info('Descargando recurso Kokoro desde %s', url)
        _download_file(url, destination)

    return model_path, voices_path


def _build_runtime() -> dict[str, Any]:
    try:
        from kokoro_onnx import Kokoro
    except ImportError as exc:
        raise RuntimeError('Faltan dependencias de Kokoro. Instala kokoro-onnx.') from exc

    provider = str(getattr(settings, 'KOKORO_ONNX_PROVIDER', '') or '').strip()
    if provider:
        os.environ['ONNX_PROVIDER'] = provider

    model_root = Path(getattr(settings, 'KOKORO_MODEL_DIR', ''))
    model_path, voices_path = ensure_model_files(model_root)

    return {
        'engine': Kokoro(str(model_path), str(voices_path)),
    }


def _get_runtime() -> dict[str, Any]:
    global _RUNTIME

    if _RUNTIME is not None:
        return _RUNTIME

    with _RUNTIME_LOCK:
        if _RUNTIME is None:
            _RUNTIME = _build_runtime()

    return _RUNTIME


def _audio_to_wav_bytes(samples: Any, sample_rate: int) -> bytes:
    import numpy as np

    normalized = np.asarray(samples, dtype=np.float32).reshape(-1)
    pcm = np.clip(normalized, -1.0, 1.0)
    pcm = (pcm * 32767.0).astype('<i2')

    with io.BytesIO() as buffer:
        with wave.open(buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(int(sample_rate))
            wav_file.writeframes(pcm.tobytes())
        return buffer.getvalue()


def synthesize_speech(text: str, requested_voice_id: str | None = None) -> dict[str, Any]:
    clean_text = _prepare_tts_text(text)
    if not getattr(settings, 'KOKORO_ENABLED', True):
        return {'success': False, 'error': 'Kokoro TTS esta deshabilitado.'}
    if not clean_text:
        return {'success': False, 'error': 'No hay texto para sintetizar.'}

    voice_id = resolve_voice_id(requested_voice_id)
    synthesis_options = _get_synthesis_options(voice_id)
    cache_dir = Path(getattr(settings, 'KOKORO_CACHE_DIR', '')) / 'kokoro' / voice_id
    cache_dir.mkdir(parents=True, exist_ok=True)

    cache_signature = '\n'.join([
        voice_id,
        clean_text,
        str(synthesis_options.get('speed')),
        str(synthesis_options.get('trim')),
    ])
    cache_key = hashlib.sha256(cache_signature.encode('utf-8')).hexdigest()
    cache_path = cache_dir / f'{cache_key}.wav'
    if cache_path.exists():
        logger.info('Kokoro cache hit para voz %s', voice_id)
        return {
            'success': True,
            'audio_bytes': cache_path.read_bytes(),
            'voice_id': voice_id,
            'cached': True,
            'provider': 'kokoro',
        }

    try:
        runtime = _get_runtime()
        samples, sample_rate = runtime['engine'].create(
            clean_text,
            voice=voice_id,
            speed=float(synthesis_options['speed']),
            lang='es',
            trim=bool(synthesis_options['trim']),
        )
        audio_bytes = _audio_to_wav_bytes(samples, sample_rate)
        temp_path = cache_path.with_suffix(cache_path.suffix + '.tmp')
        temp_path.write_bytes(audio_bytes)
        temp_path.replace(cache_path)
        logger.info('Kokoro genero audio para voz %s (%d bytes)', voice_id, cache_path.stat().st_size)
        return {
            'success': True,
            'audio_bytes': cache_path.read_bytes(),
            'voice_id': voice_id,
            'cached': False,
            'provider': 'kokoro',
            'synthesis_options': synthesis_options,
        }
    except FileNotFoundError as exc:
        logger.error('Archivo faltante de Kokoro: %s', exc)
        return {'success': False, 'error': str(exc)}
    except ValueError as exc:
        logger.warning('Parametros invalidos de Kokoro para voz %s: %s', voice_id, exc)
        return {'success': False, 'error': str(exc)}
    except RuntimeError as exc:
        logger.error('No se pudo inicializar Kokoro: %s', exc)
        return {'success': False, 'error': str(exc)}
    except Exception as exc:
        logger.error('Error inesperado usando Kokoro: %s', exc, exc_info=True)
        return {'success': False, 'error': str(exc)}