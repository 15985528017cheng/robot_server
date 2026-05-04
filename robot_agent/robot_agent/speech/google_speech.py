"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音识别模块 - 使用 Google Speech Recognition（简化版）
"""

import speech_recognition as sr


def speech_to_text_from_file(audio_file, language="zh-CN", timeout=8):
    """从音频文件识别语音（用于 Gradio 录音）
    
    参数:
        audio_file: WAV 音频文件路径
        language: 识别语言
        timeout: 超时时间（秒）
    
    返回:
        str: 识别结果，失败返回空字符串
    """
    if not audio_file:
        print("❌ 音频文件路径为空")
        return ""
    
    import os
    if not os.path.exists(audio_file):
        print(f"❌ 音频文件不存在：{audio_file}")
        return ""
    
    recognizer = sr.Recognizer()
    
    try:
        print("🔍 正在识别语音...")
        
        with sr.AudioFile(audio_file) as source:
            audio = recognizer.record(source)
        
        # 关键：必须在调用前设置超时
        recognizer.operation_timeout = timeout
        
        text = recognizer.recognize_google(audio, language=language)
        print(f"✅ 识别结果：{text}")
        return text
        
    except sr.UnknownValueError:
        print("⚠️ 无法识别语音（可能是静音或噪音）")
        return ""
    except sr.RequestError as e:
        print(f"❌ Google 语音识别服务不可用：{e}")
        raise
    except Exception as e:
        print(f"❌ 识别错误：{type(e).__name__}: {str(e)}")
        raise


def speech_to_text_from_bytes(audio_bytes, sample_rate=16000, sample_width=2, language="zh-CN", timeout=8):
    """从音频字节流识别语音（用于 WebSocket 实时通信）
    
    参数:
        audio_bytes: PCM 音频字节流
        sample_rate: 采样率
        sample_width: 位深（字节数）
        language: 识别语言
        timeout: 超时时间（秒）
    
    返回:
        str: 识别结果，失败返回空字符串
    """
    if not audio_bytes:
        print("❌ 音频字节流为空")
        return ""
    
    recognizer = sr.Recognizer()
    
    try:
        print("🔍 正在识别语音（字节流）...")
        
        # 直接将字节流转换为 AudioData，无需临时文件
        audio_data = sr.AudioData(audio_bytes, sample_rate, sample_width)
        
        # 关键：必须在调用前设置超时
        recognizer.operation_timeout = timeout
        
        text = recognizer.recognize_google(audio_data, language=language)
        print(f"✅ 识别结果：{text}")
        return text
        
    except sr.UnknownValueError:
        print("⚠️ 无法识别语音")
        return ""
    except sr.RequestError as e:
        print(f"❌ Google 语音识别服务不可用：{e}")
        raise
    except Exception as e:
        print(f"❌ 识别错误：{type(e).__name__}: {str(e)}")
        raise
