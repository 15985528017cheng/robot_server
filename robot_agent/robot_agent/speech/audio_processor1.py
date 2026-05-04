"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音处理模块 - 使用 SpeechRecognition 和 Gemini TTS
"""

import speech_recognition as sr
import pyttsx3
import io
import wave
import tempfile
import os
import asyncio
from concurrent.futures import ThreadPoolExecutor
from google import genai

TTS_SPEED = 180  # 提高语音播报速度

# 创建线程池用于异步执行
_executor = ThreadPoolExecutor(max_workers=4)

# Gemini API Key (仅用于 TTS)
GEMINI_API_KEY = "AIzaSyAk2FpgrkI25VIBh9vxOOrqPazDT4dXSZI"
try:
    tts_client = genai.Client(api_key=GEMINI_API_KEY)
except Exception as e:
    print(f"⚠️ Gemini API 初始化失败：{e}")
    tts_client = None


def speech_to_text():
    """从麦克风实时识别语音 - 使用 Google 免费语音识别"""
    recognizer = sr.Recognizer()
    with sr.Microphone() as source:
        print("🎤 请说话...")
        recognizer.adjust_for_ambient_noise(source)
        audio = recognizer.listen(source)

    try:
        # 使用 Google 免费语音识别（不需要 API Key）
        print("🔍 正在进行语音识别...")
        text = recognizer.recognize_google(audio, language="zh-CN")
        
        if text:
            print(f"📝 识别结果：{text}")
            return text
        else:
            print("❌ 语音识别返回空结果")
            return ""
            
    except sr.UnknownValueError:
        print("❌ 无法识别语音")
        return ""
    except sr.RequestError as e:
        print(f"❌ 语音识别服务请求失败：{e}")
        return ""
    except Exception as e:
        print(f"❌ 语音识别错误：{type(e).__name__}: {str(e)}")
        return ""


def speech_to_text_from_file(audio_file):
    """从音频文件识别语音（用于 Gradio 录音）- 使用 Google 免费语音识别
    
    参数:
        audio_file: 音频文件路径
    
    返回：识别的文本，失败返回空字符串
    """
    if not audio_file or not os.path.exists(audio_file):
        print(f"❌ 音频文件不存在：{audio_file}")
        return ""
    
    try:
        # 使用 SpeechRecognition 加载音频文件
        recognizer = sr.Recognizer()
        
        # 读取音频文件
        with sr.AudioFile(audio_file) as source:
            print("🔍 正在使用 Google 免费语音识别...")
            audio = recognizer.record(source)
        
        # 使用 Google 免费语音识别
        text = recognizer.recognize_google(audio, language="zh-CN")
        
        if text:
            print(f"📝 识别结果：{text}")
            return text
        else:
            print("⚠️ 语音识别结果为空")
            return ""
            
    except sr.UnknownValueError:
        print("❌ 无法识别音频中的语音")
        return ""
    except sr.RequestError as e:
        print(f"❌ 语音识别服务请求失败：{e}")
        return ""
    except Exception as e:
        print(f"❌ 语音识别错误：{type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return ""


def speech_to_text_from_bytes(audio_bytes):
    """从音频字节流识别语音（用于 WebSocket 实时通信）- 使用 Google 免费语音识别
    
    参数:
        audio_bytes: 音频字节流
    
    返回：识别的文本，失败返回空字符串
    """
    if not audio_bytes:
        return ""
    
    try:
        # 将字节流保存为临时 WAV 文件
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
            tmp_file.write(audio_bytes)
            tmp_path = tmp_file.name

        try:
            # 使用 SpeechRecognition 加载音频
            recognizer = sr.Recognizer()
            
            # 读取临时音频文件
            with sr.AudioFile(tmp_path) as source:
                print("🔍 正在使用 Google 免费语音识别...")
                audio = recognizer.record(source)
            
            # 使用 Google 免费语音识别
            text = recognizer.recognize_google(audio, language="zh-CN")
            
            if text:
                print(f"📝 识别结果：{text}")
                return text
            else:
                print("⚠️ 语音识别结果为空")
                return ""
        finally:
            # 清理临时文件
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    except sr.UnknownValueError:
        print("❌ 无法识别音频中的语音")
        return ""
    except sr.RequestError as e:
        print(f"❌ 语音识别服务请求失败：{e}")
        return ""
    except Exception as e:
        print(f"❌ 处理音频错误：{type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()
        return ""


def text_to_speech(text):
    """语音合成：使用 Gemini TTS 将文字转换为语音并播报"""
    if not text or not text.strip():
        return

    # 优先使用 Gemini TTS
    try:
        audio_bytes = text_to_speech_to_bytes(text)
        if audio_bytes:
            print(f"🔊 语音播报 (Gemini TTS): {text}")
            
            # 保存临时文件并播放 (使用.wav 扩展名，因为 text_to_speech_to_bytes 返回的是 WAV 格式)
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp_file:
                tmp_file.write(audio_bytes)
                tmp_path = tmp_file.name
            
            try:
                # 使用系统命令播放音频 - 跨平台支持
                import platform
                system = platform.system()
                
                if system == "Darwin":  # macOS
                    result = os.system(f"afplay '{tmp_path}'")
                elif system == "Windows":  # Windows
                    # 使用 Python 的 winsound 模块或默认音频播放器
                    try:
                        import winsound
                        winsound.PlaySound(tmp_path, winsound.SND_FILENAME)
                        result = 0
                    except Exception:
                        # 如果 winsound 不可用，尝试使用 PowerShell 播放
                        result = os.system(f'powershell -c "(New-Object Media.SoundPlayer \'{tmp_path}\').PlaySync();"')
                else:  # Linux
                    # 尝试使用 aplay 或其他 Linux 音频工具
                    result = os.system(f"aplay '{tmp_path}'")
                
                if result != 0:
                    print(f"⚠️ 系统音频播放失败，返回码：{result}")
            finally:
                # 清理临时文件
                if os.path.exists(tmp_path):
                    os.remove(tmp_path)
            return
    except Exception as e:
        print(f"⚠️ Gemini TTS 失败，回退到本地 TTS: {e}")
    
    # 回退到本地 pyttsx3
    engine = pyttsx3.init()
    engine.setProperty("rate", TTS_SPEED)
    engine.setProperty("volume", 0.9)

    # 设置中文语音
    voices = engine.getProperty("voices")
    for voice in voices:
        if "chinese" in voice.name.lower() or "zh" in voice.id.lower():
            engine.setProperty("voice", voice.id)
            break

    print(f"🔊 语音播报 (本地 TTS): {text}")
    engine.say(text)
    engine.runAndWait()


def text_to_speech_to_bytes(text, timeout=15, max_retries=3):
    """将文字转换为语音字节流（使用 Gemini TTS）- 增强版本

    参数:
        text: 要转换的文本
        timeout: API 调用超时时间（秒）
        max_retries: 最大重试次数
    
    返回：WAV 格式的音频字节流，失败返回 None
    """
    if not text or not text.strip():
        return None

    # 优先使用 Gemini TTS
    if tts_client:
        for attempt in range(max_retries):
            try:
                import socket
                import ssl
                # 设置套接字超时
                original_timeout = socket.getdefaulttimeout()
                socket.setdefaulttimeout(timeout)
                
                try:
                    print(f"🔊 正在调用 Gemini TTS (尝试 {attempt + 1}/{max_retries})...")
                    
                    response = tts_client.models.generate_content(
                        model="gemini-2.5-flash-preview-tts",
                        contents=text,
                        config={
                            "response_modalities": ["AUDIO"]
                        }
                    )
                    
                    # 获取音频数据
                    for part in response.candidates[0].content.parts:
                        if hasattr(part, 'inline_data') and part.inline_data:
                            inline_data = part.inline_data
                            audio_bytes = inline_data.data
                            mime_type = inline_data.mime_type if hasattr(inline_data, 'mime_type') else ""
                            
                            # 如果是 PCM 格式，转换为 WAV 格式
                            if "pcm" in mime_type.lower() or "L16" in mime_type:
                                wav_buffer = io.BytesIO()
                                with wave.open(wav_buffer, 'wb') as wav_file:
                                    wav_file.setnchannels(1)  # 单声道
                                    wav_file.setsampwidth(2)  # 16 位 = 2 字节
                                    wav_file.setframerate(24000)  # 采样率 24000
                                    wav_file.writeframes(audio_bytes)
                                wav_buffer.seek(0)
                                audio_bytes = wav_buffer.read()
                                print(f"🔊 Gemini TTS 合成完成 (PCM→WAV): {len(audio_bytes)} bytes")
                            else:
                                print(f"🔊 Gemini TTS 合成完成：{len(audio_bytes)} bytes")
                            
                            return audio_bytes
                    
                    # 如果没有找到音频数据，跳出重试
                    print("⚠️ 响应中没有音频数据")
                    break
                    
                except (ssl.SSLError, ConnectionError, OSError) as e:
                    print(f"⚠️ 网络连接错误 (尝试 {attempt + 1}/{max_retries}): {type(e).__name__}: {e}")
                    if attempt < max_retries - 1:
                        import time
                        wait_time = 2 ** attempt  # 指数退避：1s, 2s, 4s...
                        print(f"💤 等待 {wait_time}秒后重试...")
                        time.sleep(wait_time)
                    continue
                finally:
                    socket.setdefaulttimeout(original_timeout)
                    
            except Exception as e:
                print(f"⚠️ Gemini TTS 错误 (尝试 {attempt + 1}/{max_retries}): {type(e).__name__}: {e}")
                if attempt < max_retries - 1:
                    import time
                    wait_time = 2 ** attempt
                    print(f"💤 等待 {wait_time}秒后重试...")
                    time.sleep(wait_time)
        
        # 所有重试都失败
        print(f"❌ Gemini TTS 在{max_retries}次尝试后仍失败，回退到 gTTS")
    
    else:
        print("⚠️ 未配置 GEMINI_API_KEY，使用 gTTS")

    # 回退到 gTTS (gTTS 直接返回 MP3)
    try:
        from gtts import gTTS

        mp3_fp = io.BytesIO()
        tts = gTTS(text=text, lang="zh-cn", slow=False)
        tts.write_to_fp(mp3_fp)
        mp3_fp.seek(0)

        audio_bytes = mp3_fp.read()
        print(f"🔊 gTTS 合成完成 (MP3): {len(audio_bytes)} bytes")
        return audio_bytes

    except Exception as e:
        print(f"❌ TTS 错误：{e}")
        return None


async def text_to_speech_to_bytes_async(text, timeout=10):
    """异步版本的 TTS 转换"""
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(_executor, text_to_speech_to_bytes, text, timeout)
