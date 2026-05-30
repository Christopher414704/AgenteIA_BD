# -*- coding: utf-8 -*-

import os
import tempfile
from faster_whisper import WhisperModel

# Modelo recomendado para empezar:
# tiny  = mas rapido, menos preciso
# base  = rapido y decente
# small = mejor precision, un poco mas pesado
MODEL_SIZE = "small"

_model = None


def get_model():
    global _model

    if _model is None:
        # CPU/int8 es lo mas compatible en Windows.
        # Despues podemos probar device="cuda" si todo funciona bien.
        _model = WhisperModel(
            MODEL_SIZE,
            device="cpu",
            compute_type="int8"
        )

    return _model


def transcribe_audio_bytes(audio_bytes: bytes, original_filename: str = "audio.webm") -> str:
    suffix = os.path.splitext(original_filename)[1]

    if not suffix:
        suffix = ".webm"

    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temp_audio:
        temp_audio.write(audio_bytes)
        temp_path = temp_audio.name

    try:
        model = get_model()

        segments, info = model.transcribe(
            temp_path,
            language="es",
            beam_size=5,
            vad_filter=True
        )

        text_parts = []

        for segment in segments:
            text_parts.append(segment.text.strip())

        return " ".join(text_parts).strip()

    finally:
        try:
            os.remove(temp_path)
        except OSError:
            pass
