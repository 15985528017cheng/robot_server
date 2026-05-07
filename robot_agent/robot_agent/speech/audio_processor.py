"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 音频播放模块
"""

import os
import time
import tempfile
import logging

logging.getLogger('pygame').setLevel(logging.ERROR)
os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "hide"

try:
    import pygame
except ImportError:
    pygame = None

_current_player = {"is_playing": False, "should_stop": False}


def preload_voice_enrollment():
    """预加载语音合成服务"""
    print("✅ 语音服务已就绪")


def stop_audio_playback():
    """立即停止当前正在播放的音频"""
    global _current_player
    if not _current_player["is_playing"]:
        return
    _current_player["should_stop"] = True
    print("⏹️ 已发送停止信号")


def play_audio_bytes(audio_bytes, suffix=".mp3"):
    """播放音频字节流（支持中断）"""
    global _current_player
    import platform
    system = platform.system()

    _current_player["should_stop"] = False
    _current_player["is_playing"] = True

    tmp_path = None
    try:
        if system == "Windows":
            try:
                import pygame
                with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as tmp_file:
                    tmp_file.write(audio_bytes)
                    tmp_path = tmp_file.name

                try:
                    pygame.mixer.init()
                    pygame.mixer.music.load(tmp_path)
                    pygame.mixer.music.play()
                    while pygame.mixer.music.get_busy():
                        time.sleep(0.05)
                        if _current_player["should_stop"]:
                            pygame.mixer.music.stop()
                            print("⏹️ 播放已中断")
                            return False
                    return True
                finally:
                    try:
                        pygame.mixer.music.unload()
                    except:
                        pass
                    time.sleep(0.1)
                    if tmp_path and os.path.exists(tmp_path):
                        for attempt in range(3):
                            try:
                                os.remove(tmp_path)
                                break
                            except PermissionError:
                                if attempt < 2:
                                    time.sleep(0.2)
            except ImportError:
                print("⚠️ pygame 未安装，无法播放音频")
                return False
        else:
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


VOSK_AVAILABLE = False