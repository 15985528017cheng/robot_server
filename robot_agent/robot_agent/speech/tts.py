"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音合成模块 - 使用阿里云 CosyVoice TTS
"""

import os
import time
import logging
import dashscope
from dashscope.audio.tts_v2 import SpeechSynthesizer

logging.getLogger('pygame').setLevel(logging.ERROR)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

DASHSCOPE_API_KEY = "sk-7e1778786f614e3e8f960cdcaa9a683d"
COSYVOICE_MODEL = "cosyvoice-v3-flash"
COSYVOICE_VOICE = "longanyang"

dashscope.api_key = DASHSCOPE_API_KEY
dashscope.base_websocket_api_url = 'wss://dashscope.aliyuncs.com/api-ws/v1/inference'


def text_to_speech(text, auto_play=True):
    """语音合成并播报

    参数:
        text: 要转换的文本
        auto_play: 是否自动播放

    返回:
        bytes: 音频字节流
    """
    if not text or not text.strip():
        return None
    audio_bytes = text_to_speech_to_bytes(text)
    if audio_bytes and auto_play:
        from .audio_processor import play_audio_bytes
        print(f"🔊 正在播报: {text[:50]}...")
        play_audio_bytes(audio_bytes, suffix=".mp3")
    return audio_bytes


def text_to_speech_to_bytes(text, max_retries=1):
    """将文字转换为语音字节流（使用阿里云 CosyVoice）"""
    if not text or not text.strip():
        return None
    for attempt in range(max_retries):
        try:
            print(f"🔊 调用阿里云 CosyVoice TTS (尝试 {attempt + 1}/{max_retries})...")
            synthesizer = SpeechSynthesizer(model=COSYVOICE_MODEL, voice=COSYVOICE_VOICE)
            audio_bytes = synthesizer.call(text)
            if audio_bytes:
                print(f"✅ TTS 成功：{len(audio_bytes)} bytes")
                return audio_bytes
            else:
                print("❌ 响应中没有音频数据")
                return None
        except Exception as e:
            print(f"⚠️ TTS 错误 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                time.sleep(0.5)
    print(f"❌ TTS 在{max_retries}次尝试后仍失败")
    return None