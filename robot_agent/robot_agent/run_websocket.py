"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 启动 Gradio UI 服务
"""

import webbrowser
import os
from ui.gradio_ui import create_ui
from speech.audio_processor import preload_voice_enrollment


def setup_proxy():
    """自动检测并配置系统代理"""
    # 检查是否已手动配置代理
    if os.environ.get('HTTP_PROXY') or os.environ.get('HTTPS_PROXY'):
        print("✅ 检测到已配置的代理环境变量")
        return
    
    # 尝试检测 Windows 系统代理
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Microsoft\Windows\CurrentVersion\Internet Settings') as key:
            proxy_enable, _ = winreg.QueryValueEx(key, 'ProxyEnable')
            if proxy_enable:
                proxy_server, _ = winreg.QueryValueEx(key, 'ProxyServer')
                print(f"✅ 检测到 Windows 系统代理：{proxy_server}")
                
                # 自动设置环境变量
                os.environ['HTTP_PROXY'] = f'http://{proxy_server}'
                os.environ['HTTPS_PROXY'] = f'http://{proxy_server}'
                print("✅ 已自动配置代理环境变量")
                return
    except Exception as e:
        print(f"⚠️ 无法自动检测代理：{e}")
    
    # 常见代理端口尝试
    common_proxies = [
        'http://127.0.0.1:7890',   # Clash
        'http://127.0.0.1:10808',  # V2Ray
        'http://127.0.0.1:1080',   # Shadowsocks
    ]
    
    print("💡 提示：如果录音识别超时，可能需要配置代理")
    print("   常见代理地址：")
    for proxy in common_proxies:
        print(f"   - {proxy}")
    print("\n   请在代码中取消注释并修改为实际代理地址：")
    print("   # os.environ['HTTP_PROXY'] = 'http://127.0.0.1:7890'")
    print("   # os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:7890'\n")


def main():
    """主函数：启动 Gradio Web UI"""
    print("=" * 50)
    print("🚀 启动语音机器人助手")
    print("=" * 50)
    
    # 配置代理
    print("\n🔧 检查代理配置...")
    setup_proxy()
    
    # 预加载语音合成服务
    print("\n🔊 预加载语音合成服务...")
    preload_voice_enrollment()
    
    # 创建 UI
    demo = create_ui()
    
    print("\n🌐 Web UI 地址：http://127.0.0.1:7860")
    print("\n" + "=" * 50)
    print("💡 使用说明：")
    print("   1. 打开浏览器访问 http://127.0.0.1:7860")
    print("   2. 点击麦克风录音或直接输入文本")
    print("   3. AI 会自动控制机器人并语音反馈")
    print("=" * 50 + "\n")
    
    # 自动打开浏览器
    try:
        webbrowser.open("http://127.0.0.1:7860")
    except:
        pass
    
    # 运行 Gradio
    demo.launch(
        server_name="127.0.0.1",
        server_port=7860,
        share=True,
        show_error=True
    )


if __name__ == "__main__":
    main()
