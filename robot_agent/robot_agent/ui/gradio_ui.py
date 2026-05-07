"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: Web UI 界面 - 语音控制机器人，使用 PyAudio 录音
"""

import gradio as gr
from core import process_command
from speech import text_to_speech, speech_to_text_from_file, stop_audio_playback
import threading
import time
import tempfile
import wave

chat_history = []

_recording = {"is_recording": False, "frames": [], "stream": None, "p": None}
_chunk_size = 1024
_sample_rate = 16000


def audio_recording_thread():
    """后台录音线程"""
    global _recording

    while _recording["is_recording"] and _recording["stream"]:
        try:
            data = _recording["stream"].read(_chunk_size)
            _recording["frames"].append(data)
        except Exception as e:
            print(f"录音读取错误: {e}")
            break


def start_recording():
    """开始录音"""
    global _recording

    if _recording["is_recording"]:
        return chat_history, "🔴 正在录音中..."

    try:
        import pyaudio
    except ImportError:
        return chat_history, "❌ 请安装 pyaudio: pip install pyaudio"

    try:
        _recording["is_recording"] = True
        _recording["frames"] = []

        p = pyaudio.PyAudio()
        stream = p.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=_sample_rate,
            input=True,
            frames_per_buffer=_chunk_size
        )

        _recording["p"] = p
        _recording["stream"] = stream

        thread = threading.Thread(target=audio_recording_thread, daemon=True)
        thread.start()

        print("🎙️ 开始录音...")
        return chat_history, "🔴 录音中... 点击'停止录音'结束"

    except Exception as e:
        _recording["is_recording"] = False
        print(f"❌ 录音错误: {e}")
        import traceback
        traceback.print_exc()
        return chat_history, f"❌ 录音错误: {e}"


def stop_recording():
    """停止录音并处理"""
    global chat_history, _recording

    if not _recording["is_recording"]:
        return chat_history, "❌ 未在录音"

    try:
        _recording["is_recording"] = False

        if _recording["stream"]:
            _recording["stream"].stop_stream()
            _recording["stream"].close()
        if _recording["p"]:
            _recording["p"].terminate()

        frames = _recording["frames"]
        _recording["frames"] = []

        if not frames:
            return chat_history, "❌ 没有录到音频"

        temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        wf = wave.open(temp_file.name, 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(_sample_rate)
        wf.writeframes(b''.join(frames))
        wf.close()
        temp_file.close()

        print(f"💾 音频已保存: {temp_file.name}")

        stop_audio_playback()
        print("🔍 正在识别语音...")
        text = speech_to_text_from_file(temp_file.name)

        try:
            import os
            os.remove(temp_file.name)
        except:
            pass

        if not text:
            chat_history.append({"role": "user", "content": "[语音]"})
            chat_history.append({"role": "assistant", "content": "抱歉，我没有听清楚，请再说一遍"})
            return chat_history, "❌ 未能识别语音"

        print(f"✅ 识别结果：{text}")

        chat_history.append({"role": "user", "content": text})
        chat_history.append({"role": "assistant", "content": "🤖 AI 思考中..."})

        return chat_history, "🔄 识别完成，AI 处理中..."

    except Exception as e:
        print(f"❌ 错误: {e}")
        import traceback
        traceback.print_exc()
        return chat_history, f"❌ 错误: {e}"


def process_ai_response():
    """后台处理 AI 响应"""
    global chat_history

    if len(chat_history) < 2:
        return chat_history, "❌ 状态异常"

    if chat_history[-1]["content"] != "🤖 AI 思考中...":
        return chat_history, "✅ 完成"

    try:
        user_text = chat_history[-2]["content"]
        print("🤖 AI 处理中...")
        response = process_command(user_text)
        chat_history[-1] = {"role": "assistant", "content": response}
        print(f"✅ AI 回复：{response[:50]}...")

        threading.Thread(target=lambda: text_to_speech(response), daemon=True).start()

        return chat_history, "✅ 完成"

    except Exception as e:
        print(f"❌ AI 处理错误: {e}")
        chat_history[-1] = {"role": "assistant", "content": f"❌ 错误: {e}"}
        return chat_history, f"❌ 错误: {e}"


def process_text(text_input):
    """处理文本输入"""
    global chat_history

    if not text_input.strip():
        return chat_history, "请输入内容"

    try:
        stop_audio_playback()
        chat_history.append({"role": "user", "content": text_input.strip()})

        print("🤖 AI 处理中...")
        response = process_command(text_input.strip())
        chat_history.append({"role": "assistant", "content": response})
        print(f"✅ AI 回复：{response[:50]}...")

        threading.Thread(target=lambda: text_to_speech(response), daemon=True).start()

        return chat_history, "✅ 完成"

    except Exception as e:
        return chat_history, f"❌ 错误: {e}"


def clear():
    """清空对话"""
    global chat_history
    chat_history = []
    return [], "已清空"


def create_ui():
    """创建 Gradio 界面"""
    with gr.Blocks(title="语音机器人助手") as demo:
        gr.Markdown("# 🤖 语音机器人助手")
        gr.Markdown("**使用方法：** 点击'开始录音'，对着麦克风说话，说完后点击'停止录音'")

        with gr.Row():
            start_btn = gr.Button("🎙️ 开始录音", variant="primary", size="lg")
            stop_btn = gr.Button("⏹️ 停止录音", variant="stop", size="lg")

        with gr.Row():
            text_input = gr.Textbox(placeholder="或输入文字...", label="📝 文本输入")
            submit_text = gr.Button("📤 发送", variant="primary")

        chatbot = gr.Chatbot(label="💬 对话历史", height=300)
        status = gr.Textbox(label="📊 状态", value="就绪", interactive=False)

        start_btn.click(start_recording, outputs=[chatbot, status])
        stop_btn.click(stop_recording, outputs=[chatbot, status]).then(
            process_ai_response, outputs=[chatbot, status]
        )
        submit_text.click(process_text, inputs=text_input, outputs=[chatbot, status])

    return demo