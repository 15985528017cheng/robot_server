"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音处理模块 - 使用 MiniMax TTS
"""
from .audio_processor import *

# 所有功能都在 audio_processor.py 中实现，这里只导出接口
__all__ = [
    # Vosk 离线语音识别
    'VOSK_AVAILABLE',
    
    # 语音识别（使用 Google 免费服务）
    'speech_to_text_from_file',
    'speech_to_text_from_bytes',
    'speech_to_text',
    
    # MiniMax TTS
    'text_to_speech',
    'text_to_speech_to_bytes',
    'text_to_speech_to_bytes_async',
    'MiniMaxTTSClient',
    
    # 音频播放控制
    'play_audio_bytes',
    'play_audio_bytes_with_interrupt',
    'stop_audio_playback',
]