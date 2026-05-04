"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音识别模块 - 使用 Vosk（离线、快速）
"""

import json
import os
from vosk import Model, KaldiRecognizer
import wave


# Vosk 模型路径
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "vosk-model-small-cn-0.22")


class VoskSpeechRecognizer:
    """Vosk 语音识别器（离线、快速）"""
    
    def __init__(self, model_path=None, sample_rate=16000):
        """初始化识别器
        
        参数:
            model_path: Vosk 模型路径，默认使用内置模型
            sample_rate: 采样率，默认 16000 Hz
        """
        self.sample_rate = sample_rate
        self.model_path = model_path or MODEL_PATH
        
        # 检查模型是否存在
        if not os.path.exists(self.model_path):
            raise FileNotFoundError(f"Vosk 模型不存在：{self.model_path}")
        
        print(f"📦 加载 Vosk 模型：{self.model_path}")
        self.model = Model(self.model_path)
        print("✅ Vosk 模型加载完成")
    
    def speech_to_text_from_file(self, audio_file):
        """从音频文件识别语音
        
        参数:
            audio_file: WAV 音频文件路径
        
        返回:
            str: 识别出的文本，失败返回空字符串
        """
        if not audio_file:
            print("❌ 音频文件路径为空")
            return ""
        
        if not os.path.exists(audio_file):
            print(f"❌ 音频文件不存在：{audio_file}")
            return ""
        
        try:
            print("🔍 正在使用 Vosk 识别语音...")
            
            # 打开音频文件
            wf = wave.open(audio_file, "rb")
            
            # 检查音频格式
            if wf.getnchannels() != 1:
                print("⚠️ 音频不是单声道，尝试转换...")
            if wf.getsampwidth() != 2:
                print("⚠️ 音频位深不是 16-bit")
            if wf.getframerate() != self.sample_rate:
                print(f"⚠️ 音频采样率 {wf.getframerate()} Hz，期望 {self.sample_rate} Hz")
            
            # 创建识别器
            recognizer = KaldiRecognizer(self.model, self.sample_rate)
            recognizer.SetWords(True)
            
            # 读取并识别音频
            text_parts = []
            while True:
                data = wf.readframes(4000)
                if len(data) == 0:
                    break
                
                if recognizer.AcceptWaveform(data):
                    result = json.loads(recognizer.Result())
                    if "text" in result and result["text"]:
                        text_parts.append(result["text"])
            
            # 获取最终结果
            final_result = json.loads(recognizer.FinalResult())
            if "text" in final_result and final_result["text"]:
                text_parts.append(final_result["text"])
            
            wf.close()
            
            # 合并所有文本
            full_text = " ".join(text_parts).strip()
            
            if full_text:
                print(f"✅ 识别结果：{full_text}")
                return full_text
            else:
                print("⚠️ 未能识别到有效文本")
                return ""
                
        except Exception as e:
            print(f"❌ Vosk 识别错误：{type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            return ""

    def speech_to_text_from_bytes(self, audio_bytes, sample_rate=16000, sample_width=2):
        """从音频字节流识别语音
        
        参数:
            audio_bytes: PCM 音频字节流
            sample_rate: 采样率
            sample_width: 位深（字节数）
        
        返回:
            str: 识别出的文本，失败返回空字符串
        """
        if not audio_bytes:
            print("❌ 音频字节流为空")
            return ""
        
        try:
            print("🔍 正在使用 Vosk 识别语音（字节流）...")
            
            # 创建识别器
            recognizer = KaldiRecognizer(self.model, sample_rate)
            recognizer.SetWords(True)
            
            # 处理音频数据
            text_parts = []
            
            # 分块处理
            chunk_size = 4000
            for i in range(0, len(audio_bytes), chunk_size):
                chunk = audio_bytes[i:i + chunk_size]
                
                if recognizer.AcceptWaveform(chunk):
                    result = json.loads(recognizer.Result())
                    if "text" in result and result["text"]:
                        text_parts.append(result["text"])
            
            # 获取最终结果
            final_result = json.loads(recognizer.FinalResult())
            if "text" in final_result and final_result["text"]:
                text_parts.append(final_result["text"])
            
            # 合并所有文本
            full_text = " ".join(text_parts).strip()
            
            if full_text:
                print(f"✅ 识别结果：{full_text}")
                return full_text
            else:
                print("⚠️ 未能识别到有效文本")
                return ""
                
        except Exception as e:
            print(f"❌ Vosk 识别错误：{type(e).__name__}: {str(e)}")
            import traceback
            traceback.print_exc()
            return ""


# 全局识别器实例（单例模式）
_default_recognizer = None


def get_recognizer(model_path=None, sample_rate=16000):
    """获取全局语音识别器实例"""
    global _default_recognizer
    if _default_recognizer is None:
        _default_recognizer = VoskSpeechRecognizer(model_path, sample_rate)
    return _default_recognizer


def speech_to_text_from_file(audio_file, model_path=None):
    """便捷函数：从音频文件识别语音
    
    参数:
        audio_file: WAV 音频文件路径
        model_path: Vosk 模型路径（可选）
    
    返回:
        str: 识别结果
    """
    recognizer = get_recognizer(model_path)
    return recognizer.speech_to_text_from_file(audio_file)


def speech_to_text_from_bytes(audio_bytes, sample_rate=16000, sample_width=2, model_path=None):
    """便捷函数：从音频字节流识别语音
    
    参数:
        audio_bytes: PCM 音频字节流
        sample_rate: 采样率
        sample_width: 位深
        model_path: Vosk 模型路径（可选）
    
    返回:
        str: 识别结果
    """
    recognizer = get_recognizer(model_path)
    return recognizer.speech_to_text_from_bytes(audio_bytes, sample_rate, sample_width)
