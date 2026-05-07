"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音识别模块 - 使用阿里云 Fun-ASR
"""

import os
import tempfile
import wave
import logging
import pyaudio
import dashscope
from dashscope.audio.asr import Recognition

logging.getLogger('pygame').setLevel(logging.ERROR)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

DASHSCOPE_API_KEY = "sk-e11ceb99959044f6bfed5eeeb50914d6"
SAMPLE_RATE = 16000
BLOCK_SIZE = 3200

dashscope.api_key = DASHSCOPE_API_KEY
dashscope.base_websocket_api_url = 'wss://dashscope.aliyuncs.com/api-ws/v1/inference'


def speech_to_text_from_file(audio_file, language="zh-CN", timeout=30):
    """从音频文件识别语音"""
    if not audio_file or not os.path.exists(audio_file):
        print(f"❌ 音频文件不存在：{audio_file}")
        return ""

    try:
        from http import HTTPStatus
        print(f"🔍 正在识别语音... 文件: {audio_file}")

        recognition = Recognition(
            model='fun-asr-realtime',
            format='wav',
            sample_rate=16000,
            callback=None
        )

        result = recognition.call(audio_file)

        if result.status_code == HTTPStatus.OK:
            sentences = result.get_sentence()
            if isinstance(sentences, list) and len(sentences) > 0:
                text = sentences[0].get('text', '')
            elif isinstance(sentences, str):
                text = sentences
            else:
                text = ''
            print(f"✅ 识别结果：{text}")
            print(f'[Metric] requestId: {recognition.get_last_request_id()}, '
                  f'first package delay ms: {recognition.get_first_package_delay()}, '
                  f'last package delay ms: {recognition.get_last_package_delay()}')
            return text
        else:
            print(f"❌ 识别错误：{result.message}")
            return ""

    except Exception as e:
        print(f"❌ 识别错误：{type(e).__name__}: {str(e)}")
        return ""


def speech_to_text(duration=5):
    """从麦克风录音并识别语音"""
    tmp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
    tmp_path = tmp_file.name
    tmp_file.close()

    try:
        print(f"🔴 录音中... {duration}秒")

        p = pyaudio.PyAudio()
        stream = p.open(format=pyaudio.paInt16, channels=1, rate=SAMPLE_RATE, input=True)

        frames = []
        for _ in range(int(SAMPLE_RATE / BLOCK_SIZE * duration)):
            data = stream.read(BLOCK_SIZE, exception_on_overflow=False)
            frames.append(data)

        stream.stop_stream()
        stream.close()
        p.terminate()

        with wave.open(tmp_path, 'wb') as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(SAMPLE_RATE)
            wf.writeframes(b''.join(frames))

        text = speech_to_text_from_file(tmp_path)
        return text

    except Exception as e:
        print(f"❌ 录音/识别错误：{type(e).__name__}: {str(e)}")
        return ""
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)