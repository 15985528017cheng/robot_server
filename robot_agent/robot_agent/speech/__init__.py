"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音处理模块 - TTS 和 ASR
"""
from .audio_processor import (
    play_audio_bytes,
    stop_audio_playback,
    preload_voice_enrollment,
    VOSK_AVAILABLE,
)
from .tts import (
    text_to_speech,
    text_to_speech_to_bytes,
)
from .asr import (
    speech_to_text,
    speech_to_text_from_file,
)

__all__ = [
    'VOSK_AVAILABLE',
    'speech_to_text',
    'speech_to_text_from_file',
    'text_to_speech',
    'text_to_speech_to_bytes',
    'play_audio_bytes',
    'stop_audio_playback',
    'preload_voice_enrollment',
]