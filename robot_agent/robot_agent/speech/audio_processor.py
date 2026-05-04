"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音处理模块 - 使用 MiniMax TTS（简化版）
"""

import os
import time
import tempfile
import threading
import logging
import requests 
# 屏蔽 Pygame 的弃用警告和欢迎语
logging.getLogger('pygame').setLevel(logging.ERROR)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

try:
    import pygame
except ImportError:
    pygame = None

# MiniMax API Key
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "sk-cp-eZHGiDCWsojPHXV9lpPKYgUvZkhfMgbVgmSe5KtaOB5Re68T1dzirPkpITwYAMxsEQA_AMkgAWp-ZVvpk422NqPSfL-z3F0wcnOAHCBgZQYT1wrToOQLmso")

# 全局播放控制
_current_player = {"is_playing": False, "should_stop": False}


def stop_audio_playback():
    """立即停止当前正在播放的音频"""
    global _current_player
    
    if not _current_player["is_playing"]:
        return
    
    _current_player["should_stop"] = True
    print("⏹️ 已发送停止信号")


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
        print(f"🔊 正在播报: {text[:50]}...")
        play_audio_bytes(audio_bytes, suffix=".mp3")
    
    return audio_bytes


def play_audio_bytes(audio_bytes, suffix=".mp3"):
    """播放音频字节流（支持中断）"""
    global _current_player
    
    import platform
    system = platform.system()
    
    # 重置停止标志
    _current_player["should_stop"] = False
    _current_player["is_playing"] = True
    
    tmp_path = None
    
    try:
        if system == "Windows":
            try:
                import pygame
                # 创建临时文件
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
                    tmp_file.write(audio_bytes)
                    tmp_path = tmp_file.name
                
                try:
                    pygame.mixer.init()
                    pygame.mixer.music.load(tmp_path)
                    pygame.mixer.music.play()
                    
                    import time
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.05)
                        
                        # 检测是否需要中断
                        if _current_player["should_stop"]:
                            pygame.mixer.music.stop()
                            print("⏹️ 播放已中断")
                            return False
                    
                    return True
                finally:
                    # 关键：先卸载音乐，再删除文件
                    try:
                        pygame.mixer.music.unload()
                    except:
                        pass
                    
                    # 等待一小段时间让系统释放文件句柄
                    import time
                    time.sleep(0.1)
                    
                    # 多次尝试删除文件
                    if tmp_path and os.path.exists(tmp_path):
                        for attempt in range(3):
                            try:
                                os.remove(tmp_path)
                                break
                            except PermissionError:
                                if attempt < 2:
                                    time.sleep(0.2)
                                else:
                                    print(f"⚠️ 无法删除临时文件：{tmp_path}")
            except ImportError:
                print("⚠️ pygame 未安装，无法播放音频")
                return False
        else:
            # macOS/Linux
            tmp_fd, tmp_path = tempfile.mkstemp(suffix=suffix)
            try:
                with os.fdopen(tmp_fd, 'wb') as f:
                    f.write(audio_bytes)
                
                if system == "Darwin":
                    os.system(f"afplay '{tmp_path}'")
                else:
                    os.system(f"paplay '{tmp_path}' 2>/dev/null || aplay '{tmp_path}'")
                
                return True
            finally:
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
    finally:
        _current_player["is_playing"] = False
        _current_player["should_stop"] = False


def text_to_speech_to_bytes(text, max_retries=1):
    """将文字转换为语音字节流（使用 MiniMax TTS）
    
    参数:
        text: 要转换的文本
        max_retries: 最大重试次数
    
    返回：MP3 格式的音频字节流，失败返回 None
    """
    if not text or not text.strip():
        return None

    for attempt in range(max_retries):
        try:
            print(f"🔊 调用 MiniMax TTS (尝试 {attempt + 1}/{max_retries})...")
            
            url = "https://api.minimaxi.com/v1/t2a_v2"
            headers = {
                "Authorization": f"Bearer {MINIMAX_API_KEY}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "speech-2.8-hd",
                "text": text,
                "stream": False,
                "voice_setting": {
                    "voice_id": "male-qn-qingse",
                    "speed": 1.3,
                    "vol": 1,
                    "pitch": 0,
                    "emotion": "happy"
                },
                "audio_setting": {
                    "sample_rate": 32000,
                    "bitrate": 128000,
                    "format": "mp3",
                    "channel": 1
                },
                "subtitle_enable": False
            }
            
            response = requests.post(url, headers=headers, json=data, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            
            if 'data' in result and 'audio' in result['data']:
                audio_hex = result['data']['audio']
                audio_bytes = bytes.fromhex(audio_hex)
                print(f"✅ TTS 成功：{len(audio_bytes)} bytes")
                return audio_bytes
            else:
                print("❌ 响应中没有音频数据")
                return None
                
        except Exception as e:
            print(f"⚠️ TTS 错误 (尝试 {attempt + 1}/{max_retries}): {e}")
            if attempt < max_retries - 1:
                import time
                time.sleep(0.5)
    
    print(f"❌ TTS 在{max_retries}次尝试后仍失败")
    return None


def speech_to_text_from_file(audio_file):
    """从音频文件识别语音（使用 Vosk，离线快速）"""
    try:
        from .vosk_speech import speech_to_text_from_file as vosk_recognize
        return vosk_recognize(audio_file)
    except Exception as e:
        print(f"⚠️ Vosk 识别失败：{e}")
        print("💡 回退到 Google Speech Recognition...")
        from .google_speech import speech_to_text_from_file as google_recognize
        return google_recognize(audio_file)


def speech_to_text_from_bytes(audio_bytes):
    """从音频字节流识别语音（使用 Vosk，离线快速）"""
    try:
        from .vosk_speech import speech_to_text_from_bytes as vosk_recognize_bytes
        return vosk_recognize_bytes(audio_bytes)
    except Exception as e:
        print(f"⚠️ Vosk 识别失败：{e}")
        print("💡 回退到 Google Speech Recognition...")
        from .google_speech import speech_to_text_from_bytes as google_recognize_bytes
        return google_recognize_bytes(audio_bytes)
