# 语音机器人助手

## 📋 项目简介

通过语音或文本控制 ABB 工业机器人，支持自然语言交互。

## 🚀 快速启动

```bash
cd robot_agent/robot_agent
python run_websocket.py
```

访问：http://127.0.0.1:7860

## 💡 使用方式

### 1. 语音控制
- 点击麦克风 🎤 按钮
- 按住录音，说完松开
- AI 自动识别并执行

### 2. 文本控制
- 在文本框输入指令
- 按 Enter 或点击发送

## 🎯 支持的指令示例

### 激光控制
- "打开激光" / "关闭激光"
- "设置激光功率为 3000 瓦"

### 保护气控制
- "打开保护气" / "关闭保护气"

### 送粉器控制
- "打开送粉器 1" / "关闭送粉器 2"

### 机器人运动
- "前进 100 毫米"
- "向左移动"
- "上升到安全位置"
- "关节运动到角度 0, -90, 90, 0, 45, 0"

### 其他
- "等待 2 秒"
- "初始化机器人"

## 🏗️ 系统架构

```
用户输入 (语音/文本)
    ↓
Google Speech Recognition (语音识别)
    ↓
MiniMax LLM (意图理解 + Function Calling)
    ↓
Robot Server API (执行命令)
    ↓
MiniMax TTS (语音播报)
```

## ⚙️ 配置说明

### 环境变量

```bash
# MiniMax API Key（已内置默认值）
export MINIMAX_API_KEY="your-api-key"

# 机器人服务器地址
export ROBOT_SERVER_URL="http://127.0.0.1:5002"
```

### Google 语音识别代理配置

如果在中国大陆使用，需要配置代理访问 Google 服务：

编辑 `speech/google_speech.py`，在初始化时设置：

```python
import os
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'
```

## 📦 依赖安装

```bash
pip install gradio speech_recognition requests pygame
```

## 🔧 核心模块说明

| 模块 | 功能 |
|------|------|
| `core/robot_agent_core.py` | AI 智能体，Function Calling |
| `speech/google_speech.py` | Google 语音识别 |
| `speech/audio_processor.py` | MiniMax TTS 语音合成 |
| `ui/gradio_ui.py` | Web 界面 |
| `run_websocket.py` | 启动脚本 |

## ⚠️ 注意事项

1. **网络连接**：需要访问 Google 和 MiniMax API
2. **音频设备**：确保麦克风正常工作
3. **机器人服务器**：确保 Robot Server 已启动
4. **ffmpeg**：TTS 播放需要安装 ffmpeg（可选）

## 🐛 常见问题

### 语音识别失败
- 检查网络连接
- 配置代理访问 Google
- 确保说话清晰

### TTS 播报失败
- 检查 MiniMax API Key
- 确认网络连接正常

### 机器人控制失败
- 检查 Robot Server 是否运行
- 确认 SERVER_URL 配置正确