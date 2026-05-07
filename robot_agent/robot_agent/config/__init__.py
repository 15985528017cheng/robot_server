"""配置模块"""
from .settings import *
"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 核心配置文件
"""

# OpenAI API 配置
API_KEY = "a7425832-75a5-4f53-853c-44fad94bf4a7"
BASE_URL = "https://modelgateway.nioint.com/publicService/v1"
MODEL_NAME = "DeepSeek-V3.1"

# 模型参数
TEMPERATURE = 0.7
MAX_TOKENS = 500

# 语音识别配置
SAMPLE_RATE = 16000
CHANNELS = 1
CHUNK_SIZE = 1024
RECORD_SECONDS = 5

# 语音合成配置
TTS_LANGUAGE = "zh"
TTS_SPEED = 150

# 机器人控制服务器配置
ROBOT_SERVER_URL = "http://127.0.0.1:5002"
