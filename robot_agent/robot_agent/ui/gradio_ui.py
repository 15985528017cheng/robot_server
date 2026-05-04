"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: Web UI 界面（基于 Gradio）- 语音控制机器人，带实时反馈
"""

import gradio as gr
from core import process_command
from speech import text_to_speech, speech_to_text_from_file, stop_audio_playback
import threading
import tempfile
import time


# 对话历史存储
chat_history = []


def record_and_recognize():
    """快速录音并识别（使用 PyAudio + Google 识别）"""
    try:
        import pyaudio
        import wave
    except ImportError:
        return format_chat_history(), "❌ 请安装 PyAudio：pip install pyaudio"
    
    global chat_history
    
    print(f"\n🎤 开始录音！请说话...")
    print("💡 提示：说完话后等待 2 秒会自动停止\n")
    
    # 创建临时文件
    temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
    audio_file = temp_file.name
    temp_file.close()
    
    # 录音配置
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 16000
    
    # 开始录音
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT,
                   channels=CHANNELS,
                   rate=RATE,
                   input=True,
                   frames_per_buffer=CHUNK)
    
    frames = []
    start_time = time.time()
    silence_threshold = 500  # 静音阈值
    silence_duration = 0  # 静音持续时间
    max_silence = 2.0  # 最大静音时长（秒），超过则自动停止
    is_recording = True
    
    print("   🎙️ 正在录音...")
    
    while is_recording:
        data = stream.read(CHUNK)
        frames.append(data)
        
        # 检测音量（简单判断是否有声音）
        import struct
        samples = struct.unpack(f"{len(data)//2}h", data)
        avg_volume = sum(abs(s) for s in samples) / len(samples)
        
        elapsed = time.time() - start_time
        
        if avg_volume < silence_threshold:
            silence_duration += CHUNK / RATE
        else:
            silence_duration = 0
        
        # 如果静音超过设定时间，自动停止
        if silence_duration >= max_silence and elapsed > 3:  # 至少录3秒
            print(f"\n   ⏸️ 检测到静音 {max_silence} 秒，自动停止录音")
            is_recording = False
        
        # 显示进度和音量
        progress_bar_len = 30
        progress = min(int(elapsed / 30 * progress_bar_len), progress_bar_len)
        bar = "█" * progress + "░" * (progress_bar_len - progress)
        volume_indicator = "🔊" if avg_volume > silence_threshold else "🔇"
        print(f"\r   [{bar}] {elapsed:.1f}s {volume_indicator}", end="", flush=True)
        
        # 最长录音限制（30秒）
        if elapsed >= 30:
            print(f"\n   ⏱️ 达到最长录音时间 30 秒，自动停止")
            is_recording = False
    
    print("\n\n✅ 录音完成！\n")
    
    # 停止录音
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    # 保存音频文件
    wf = wave.open(audio_file, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(RATE)
    wf.writeframes(b''.join(frames))
    wf.close()
    
    print(f"💾 音频已保存：{audio_file}")
    
    # 立即开始识别
    try:
        stop_audio_playback()
        
        print("🔍 正在识别语音...")
        from speech.google_speech import speech_to_text_from_file
        text = speech_to_text_from_file(audio_file)
        
        if not text:
            return format_chat_history(), "❌ 未能识别语音，请清晰说话后重试"
        
        print(f"✅ 识别结果：{text}")
        
        # 添加到历史
        chat_history.append({"role": "user", "content": text})
        
        # AI 对话处理
        print("🤖 AI 处理中...")
        response = process_command(text)
        chat_history.append({"role": "assistant", "content": response})
        
        print(f"✅ AI 回复：{response[:50]}...")
        
        # 自动语音播报（后台线程）
        status_message = "✅ 执行完成"
        if response:
            try:
                print("🔊 正在播报回复...")
                
                def play_in_background():
                    text_to_speech(response, auto_play=True)
                
                thread = threading.Thread(target=play_in_background, daemon=True)
                thread.start()
                
                status_message = "✅ 执行完成，正在播报..."
            except Exception as e:
                status_message = f"⚠️ 执行成功但播报失败：{e}"
        
        # 清理临时文件
        try:
            import os
            os.remove(audio_file)
        except:
            pass
        
        return format_chat_history(), status_message
    
    except Exception as e:
        error_msg = f"❌ 处理异常：{type(e).__name__}: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return format_chat_history(), error_msg


def format_chat_history():
    """格式化聊天记录为 Gradio messages 格式"""
    formatted = []
    for msg in chat_history:
        if msg["role"] == "user":
            formatted.append({"role": "user", "content": "🗣️ " + msg["content"]})
        elif msg["role"] == "assistant":
            formatted.append({"role": "assistant", "content": "🤖 " + msg["content"]})
    return formatted


def process_voice_conversation(audio_file, auto_speak=True):
    """处理语音对话：录音→识别→AI处理→机器人控制→播报"""
    global chat_history
    
    if not audio_file:
        return format_chat_history(), "❌ 未检测到录音，请重新录音"
    
    import os
    if not os.path.exists(audio_file):
        return format_chat_history(), "❌ 录音文件不存在"
    
    try:
        # 1. 停止之前的播放
        stop_audio_playback()
        
        # 2. 语音识别
        print("🔍 正在识别语音...")
        text = speech_to_text_from_file(audio_file)
        
        if not text:
            return format_chat_history(), "❌ 未能识别语音，请清晰说话后重试"
        
        print(f"✅ 识别结果：{text}")
        
        # 3. 添加到历史
        chat_history.append({"role": "user", "content": text})
        
        # 4. AI 对话处理
        print("🤖 AI 处理处理中...")
        response = process_command(text)
        chat_history.append({"role": "assistant", "content": response})
        
        print(f"✅ AI 回复：{response[:50]}...")
        
        # 5. 自动语音播报（后台线程，不阻塞 UI）
        status_message = "✅ 执行完成"
        if auto_speak and response:
            try:
                print("🔊 正在播报回复...")
                
                def play_in_background():
                    text_to_speech(response, auto_play=True)
                
                thread = threading.Thread(target=play_in_background, daemon=True)
                thread.start()
                
                status_message = "✅ 执行完成，正在播报..."
            except Exception as e:
                status_message = f"⚠️ 执行成功但播报失败：{e}"
        
        return format_chat_history(), status_message
    
    except Exception as e:
        error_msg = f"❌ 处理异常：{type(e).__name__}: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return format_chat_history(), error_msg


def process_text_conversation(text_input, auto_speak=True):
    """处理文本对话"""
    global chat_history
    
    if not text_input or not text_input.strip():
        return format_chat_history(), "请输入内容"
    
    try:
        stop_audio_playback()
        
        chat_history.append({"role": "user", "content": text_input.strip()})
        
        response = process_command(text_input.strip())
        chat_history.append({"role": "assistant", "content": response})
        
        status_message = "✅ 执行完成"
        if auto_speak and response:
            try:
                def play_in_background():
                    text_to_speech(response, auto_play=True)
                
                thread = threading.Thread(target=play_in_background, daemon=True)
                thread.start()
                
                status_message = "✅ 执行完成，正在播报..."
            except Exception as e:
                status_message = f"⚠️ 执行成功但播报失败：{e}"
        
        return format_chat_history(), status_message
    
    except Exception as e:
        error_msg = f"❌ 处理异常：{e}"
        print(error_msg)
        return format_chat_history(), error_msg


def clear_conversation():
    """清空对话历史"""
    global chat_history
    chat_history = []
    stop_audio_playback()
    return [], "对话已清空"


def create_ui():
    """创建 Gradio 界面 - 带实时加载反馈"""
    
    import os
    
    # ⚠️ 如果您在中国大陆，必须配置代理才能访问 Google 服务
    # os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'
    # os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'
    
    if not (os.environ.get('HTTP_PROXY') or os.environ.get('HTTPS_PROXY')):
        print("⚠️ 警告：未检测到代理配置")
        print("   如果录音识别超时，请配置代理")
    
    with gr.Blocks(title="语音机器人助手") as demo:
        gr.Markdown("""
        # 🤖 语音机器人助手
        
        **使用说明：**
        1. 点击"🎤 快速录音"按钮，会自动倒计时录音 5 秒
        2. 也可以直接在文本框输入指令
        3. AI 会自动控制机器人并语音反馈
        """)
        
        # 聊天显示
        chat_display = gr.Chatbot(label="💬 对话历史", height=400)
        
        # 状态显示
        status_display = gr.Textbox(
            label="📊 状态",
            value="就绪",
            interactive=False
        )
        
        # 输入区域
        with gr.Row():
            text_input = gr.Textbox(
                label="📝 文本输入",
                placeholder="请输入文字或直接录音...",
                lines=2,
                scale=3
            )
            
            # 快速录音按钮
            with gr.Column(scale=2):
                gr.Markdown("### 🎤 快速录音")
                record_btn = gr.Button("🔴 开始录音", variant="primary", size="lg")
                gr.Markdown("**使用说明：**\n- 点击后倒计时 3-2-1 开始录音\n- 说完话后等待 2 秒会自动停止\n- 最长录音时间 30 秒")
                duration_slider = gr.Slider(
                    minimum=3,
                    maximum=10,
                    value=5,
                    step=1,
                    label="录音时长（秒）"
                )
        
        # 控制选项
        auto_speak_checkbox = gr.Checkbox(label="🔊 自动语音播报", value=True)
        
        # 按钮
        with gr.Row():
            submit_btn = gr.Button("📤 发送", variant="primary")
            clear_btn = gr.Button("🗑️ 清空", variant="secondary")
        
        # 绑定事件 - 快速录音按钮
        record_btn.click(
            fn=record_and_recognize,
            inputs=[],
            outputs=[chat_display, status_display],
            show_progress="full"
        )
        
        # 绑定事件 - 文本输入
        text_input.submit(
            fn=process_text_conversation,
            inputs=[text_input, auto_speak_checkbox],
            outputs=[chat_display, status_display],
            show_progress="full"
        )
        
        # 绑定事件 - 发送按钮
        submit_btn.click(
            fn=lambda text, auto: process_text_conversation(text, auto),
            inputs=[text_input, auto_speak_checkbox],
            outputs=[chat_display, status_display],
            show_progress="full"
        )
        
        # 绑定事件 - 清空
        clear_btn.click(
            fn=clear_conversation,
            inputs=[],
            outputs=[chat_display, status_display]
        )
    
    return demo
