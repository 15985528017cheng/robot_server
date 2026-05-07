"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 语音机器人主程序
"""

from speech.audio_processor import speech_to_text, text_to_speech
from core.robot_agent_core import process_command


def main():
    """主循环：语音交互"""
    print("🤖 语音机器人已启动")
    print("=" * 40)
    
    while True:
        try:
            # 1. 语音识别
            print("\n🎤 等待语音输入...")
            user_input = speech_to_text()
            
            if not user_input:
                text_to_speech("抱歉，我没有听清楚，请再说一遍")
                continue
            
            # 退出指令
            if user_input in ["退出", "再见", "拜拜"]:
                text_to_speech("再见，期待下次为您服务")
                break
            
            # 2. 智能处理
            print("🤔 思考中...")
            response = process_command(user_input)
            
            # 3. 语音播报
            text_to_speech(response)
            
        except KeyboardInterrupt:
            print("\n👋 程序已终止")
            break
        except Exception as e:
            print(f"❌ 错误：{e}")
            text_to_speech("系统出现错误，请稍后再试")


if __name__ == "__main__":
    main()
