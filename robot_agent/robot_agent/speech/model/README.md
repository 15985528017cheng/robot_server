# Vosk 语音识别模型安装指南

## 📦 快速安装

### 方法 1: 自动下载（推荐）

运行以下 Python 脚本自动下载并解压模型：

```python
import os
import urllib.request
import zipfile

# 模型信息
MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-cn-0.22.zip"
MODEL_DIR = "robot_agent/robot_agent/speech/model"
MODEL_NAME = "vosk-model-small-cn-0.22"

# 创建目录
os.makedirs(MODEL_DIR, exist_ok=True)

# 下载模型
print(f"正在下载模型：{MODEL_NAME}...")
zip_path = os.path.join(MODEL_DIR, f"{MODEL_NAME}.zip")
urllib.request.urlretrieve(MODEL_URL, zip_path)

# 解压模型
print("正在解压模型...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(MODEL_DIR)

# 删除压缩包
os.remove(zip_path)

print(f"✅ 模型安装完成：{os.path.join(MODEL_DIR, MODEL_NAME)}")
```

### 方法 2: 手动下载

1. **访问下载页面**:
   - https://alphacephei.com/vosk/models
   - 或镜像：https://github.com/alphacep/vosk-models

2. **下载中文小模型**:
   - 文件名：`vosk-model-small-cn-0.22.zip`
   - 大小：约 50MB
   - 适用：普通话识别

3. **解压到项目目录**:
   ```
   robot_agent/
   └── robot_agent/
       └── speech/
           └── model/
               └── vosk-model-small-cn-0.22/
                   ├── am/
                   ├── graph/
                   ├── ivector/
                   └── conf/
   ```

## 🔧 安装依赖

```bash
pip install vosk
pip install librosa soundfile  # 用于音频格式转换
```

## ✅ 验证安装

运行测试脚本：

```bash
python test/test_vosk.py
```

## 📊 模型对比

| 模型 | 大小 | 速度 | 准确率 | 推荐场景 |
|------|------|------|--------|----------|
| small | ~50MB | ⚡⚡⚡ | ★★★ | 实时对话、嵌入式设备 |
| medium | ~200MB | ⚡⚡ | ★★★★ | 一般应用 |
| large | ~500MB | ⚡ | ★★★★★ | 高精度要求场景 |

## 💡 使用说明

1. **首次运行**会自动加载模型（约 5-10 秒）
2. **后续运行**会使用缓存的模型（秒级响应）
3. **识别速度**：实时率约 0.3-0.5 倍（快于实时）
4. **离线工作**：完全不需要网络连接

## 🎯 优势对比 Vosk vs Whisper

| 特性 | Vosk | Whisper |
|------|------|---------|
| 速度 | ⚡⚡⚡ 极快 | ⚡⚡ 中等 |
| 准确率 | ★★★★ | ★★★★★ |
| 资源占用 | 低 (50MB) | 高 (150MB+) |
| CPU 友好 | ✅ 是 | ❌ 需要 GPU 加速 |
| 离线工作 | ✅ 是 | ✅ 是 |
| 实时性 | ✅ 流式识别 | ❌ 批量处理 |

## 🔍 故障排除

### 问题 1: 模型路径不存在
```
❌ Vosk 模型路径不存在：...
```
**解决**: 按照上述步骤下载并放置到正确位置

### 问题 2: 音频格式不匹配
```
⚠️ 音频不是单声道，需要转换
```
**解决**: 系统会自动转换，确保安装了 `librosa` 和 `soundfile`

### 问题 3: 识别结果为空
**可能原因**:
- 录音质量差（环境噪音大）
- 说话声音太小
- 方言口音重

**建议**:
- 在安静环境测试
- 对着麦克风清晰说话
- 语速适中
