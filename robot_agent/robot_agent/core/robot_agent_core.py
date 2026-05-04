"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: LangChain 机器人智能体 - 使用 MiniMax Function Calling（优化版）
"""

import os
import json
import requests
import time
from typing import List

# 从环境变量获取 MiniMax API Key
API_KEY = os.getenv("MINIMAX_API_KEY", "sk-cp-eZHGiDCWsojPHXV9lpPKYgUvZkhfMgbVgmSe5KtaOB5Re68T1dzirPkpITwYAMxsEQA_AMkgAWp-ZVvpk422NqPSfL-z3F0wcnOAHCBgZQYT1wrToOQLmso")
MODEL_NAME = "MiniMax-M2.7"

# 机器人控制服务器 URL
try:
    from config import ROBOT_SERVER_URL
except ImportError:
    ROBOT_SERVER_URL = "http://127.0.0.1:5002"

SERVER_URL = os.getenv("ROBOT_SERVER_URL", ROBOT_SERVER_URL)


def send_robot_command(command: str, params: List[float]) -> str:
    """发送机器人命令到服务器"""
    try:
        start_time = time.time()
        
        # 根据命令类型设置不同的超时时间
        if command in ["MOVEABSJ", "MOVEL"]:
            timeout = 90  # 运动命令：设置为 90 秒，确保长距离运动不中断
        elif command == "WAIT_TIME":
            # 等待命令：根据等待时间动态设置超时
            wait_seconds = params[0] if params else 1
            timeout = wait_seconds + 30  # 增加缓冲时间
        else:
            timeout = 30  # 其他命令
        
        print(f"   ⏳ 正在发送命令 {command} (超时限制: {timeout}s)...")
        response = requests.post(
            f"{SERVER_URL}/api/robot/command",
            json={"command": command, "params": params},
            timeout=timeout
        )
        elapsed = time.time() - start_time
        
        result = response.json()
        if result.get("success"):
            print(f"   ⚡ 命令执行成功（耗时 {elapsed:.2f}秒）")
            return f"✅ 命令 {command} 执行成功"
        else:
            # 即使 success 为 false，也要看具体消息
            msg = result.get('message', '未知错误')
            print(f"   ⚠️ 服务器返回：{msg}")
            
            # 关键优化：如果提示“可能仍在执行”，则视为一种特殊的“进行中”状态反馈给 AI
            if "可能仍在执行中" in msg or "仍在运动中" in msg:
                return f"ℹ️ 机器人正在执行 {command} 指令，请稍候观察其实际动作。"
            return f"⚠️ 状态反馈：{msg}"
            
    except requests.exceptions.Timeout:
        return f"⚠️ 指令发送等待超时（{timeout}秒），但机器人可能仍在运动中，请观察实际状态"
    except Exception as e:
        return f"❌ 连接机器人服务器失败：{str(e)}"


def set_laser_power(power: int) -> str:
    """设置激光功率"""
    try:
        start_time = time.time()
        response = requests.post(
            f"{SERVER_URL}/api/laser/power",
            json={"power": power},
            timeout=3
        )
        elapsed = time.time() - start_time
        
        result = response.json()
        if result.get("success"):
            print(f"   ⚡ 激光功率设置完成（耗时 {elapsed:.2f}秒）")
            return f"✅ 激光功率已设置为 {power}W"
        return f"❌ 设置失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_laser() -> str:
    """切换激光开关"""
    try:
        start_time = time.time()
        response = requests.post(f"{SERVER_URL}/api/laser/toggle", timeout=3)
        elapsed = time.time() - start_time
        
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("laser_status") else "关闭"
            print(f"   ⚡ 激光切换完成（耗时 {elapsed:.2f}秒）")
            return f"✅ 激光已{status}"
        return f"❌ 切换失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_gas() -> str:
    """切换保护气开关"""
    try:
        start_time = time.time()
        response = requests.post(f"{SERVER_URL}/api/gas/toggle", timeout=3)
        elapsed = time.time() - start_time
        
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("gas_status") else "关闭"
            print(f"   ⚡ 保护气切换完成（耗时 {elapsed:.2f}秒）")
            return f"✅ 保护气已{status}"
        return f"❌ 切换失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_powder(powder_num: int = 1) -> str:
    """切换送粉器开关"""
    try:
        start_time = time.time()
        response = requests.post(
            f"{SERVER_URL}/api/powder/toggle",
            json={"powder_num": powder_num},
            timeout=3
        )
        elapsed = time.time() - start_time
        
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("powder_status") else "关闭"
            print(f"   ⚡ 送粉器{powder_num}切换完成（耗时 {elapsed:.2f}秒）")
            return f"✅ 送粉器{powder_num}已{status}"
        return f"❌ 切换失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def move_abs_j(j1: float, j2: float, j3: float, j4: float, j5: float, j6: float) -> str:
    """绝对关节运动"""
    return send_robot_command("MOVEABSJ", [j1, j2, j3, j4, j5, j6])


def move_l(x: float, y: float, z: float, q1: float, q2: float, q3: float, q4: float) -> str:
    """直线运动"""
    return send_robot_command("MOVEL", [x, y, z, q1, q2, q3, q4])


def wait_time(seconds: float) -> str:
    """等待时间"""
    return send_robot_command("WAIT_TIME", [seconds])


# 工具定义（用于 Function Calling）
tools = [
    {
        "type": "function",
        "function": {
            "name": "set_laser_power",
            "description": "设置激光功率（单位：瓦特）",
            "parameters": {
                "type": "object",
                "properties": {
                    "power": {"type": "integer", "description": "激光功率值，范围 1000-6000"}
                },
                "required": ["power"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "toggle_laser",
            "description": "开启或关闭激光",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "toggle_gas",
            "description": "开启或关闭保护气",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "toggle_powder",
            "description": "开启或关闭送粉器",
            "parameters": {
                "type": "object",
                "properties": {
                    "powder_num": {
                        "type": "integer",
                        "description": "送粉器编号 (1-4)，默认为 1"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_abs_j",
            "description": "控制机器人 6 个轴的绝对角度运动",
            "parameters": {
                "type": "object",
                "properties": {
                    "j1": {"type": "number", "description": "第 1 轴角度 (度)"},
                    "j2": {"type": "number", "description": "第 2 轴角度 (度)"},
                    "j3": {"type": "number", "description": "第 3 轴角度 (度)"},
                    "j4": {"type": "number", "description": "第 4 轴角度 (度)"},
                    "j5": {"type": "number", "description": "第 5 轴角度 (度)"},
                    "j6": {"type": "number", "description": "第 6 轴角度 (度)"}
                },
                "required": ["j1", "j2", "j3", "j4", "j5", "j6"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_l",
            "description": "控制机器人末端直线运动到目标位置",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "number", "description": "X 坐标 (mm)"},
                    "y": {"type": "number", "description": "Y 坐标 (mm)"},
                    "z": {"type": "number", "description": "Z 坐标 (mm)"},
                    "q1": {"type": "number", "description": "四元数 Q1"},
                    "q2": {"type": "number", "description": "四元数 Q2"},
                    "q3": {"type": "number", "description": "四元数 Q3"},
                    "q4": {"type": "number", "description": "四元数 Q4"}
                },
                "required": ["x", "y", "z", "q1", "q2", "q3", "q4"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "wait_time",
            "description": "等待指定时间（秒）",
            "parameters": {
                "type": "object",
                "properties": {
                    "seconds": {"type": "number", "description": "等待时间 (秒)"}
                },
                "required": ["seconds"]
            }
        }
    }
]

tool_functions = {
    "set_laser_power": set_laser_power,
    "toggle_laser": toggle_laser,
    "toggle_gas": toggle_gas,
    "toggle_powder": toggle_powder,
    "move_abs_j": move_abs_j,
    "move_l": move_l,
    "wait_time": wait_time
}


system_prompt = """你是 ABB 工业机器人语音助手。

你的职责：
1. 理解用户的自然语言指令
2. 调用相应工具控制机器人
3. 简洁反馈执行结果

可控制的设备：
- 激光系统（开关、功率调节）
- 保护气系统（开关）
- 送粉器（1-4号，开关）
- 机器人运动（关节运动、直线运动）
- 等待功能

注意：
- 只回答与机器人控制相关的问题
- 执行命令后简要说明结果
- 如果用户指令不明确，请询问澄清
"""


def call_llm(messages: list, tools: list = None):
    """调用 MiniMax 大模型（HTTP API）"""
    try:
        url = "https://api.minimaxi.com/v1/text/chatcompletion_v2"
        headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
        
        # 转换消息格式为 MiniMax 格式
        minimax_messages = []
        system_instruction = None
        
        for msg in messages:
            if msg["role"] == "system":
                system_instruction = msg["content"]
            elif msg["role"] == "user":
                minimax_messages.append({
                    "role": "user",
                    "content": msg["content"]
                })
            elif msg["role"] == "assistant":
                if "tool_calls" in msg and msg["tool_calls"]:
                    tool_call = msg["tool_calls"][0]
                    minimax_messages.append({
                        "role": "assistant",
                        "content": "",
                        "function_call": {
                            "name": tool_call["function"]["name"],
                            "arguments": tool_call["function"]["arguments"]
                        }
                    })
                else:
                    minimax_messages.append({
                        "role": "assistant",
                        "content": msg.get("content", "")
                    })
            elif msg["role"] == "tool":
                minimax_messages.append({
                    "role": "user",
                    "content": f"函数 {msg.get('name', 'unknown')} 返回：{msg['content']}"
                })
        
        # 构建请求数据
        data = {
            "model": MODEL_NAME,
            "messages": minimax_messages,
            "max_tokens": 300  # 减少 token 数量，加快速度
        }
        
        if system_instruction:
            data["messages"].insert(0, {
                "role": "system",
                "content": system_instruction
            })
        
        if tools:
            data["tools"] = tools
        
        start_time = time.time()
        print(f"📡 调用 MiniMax API...")
        
        response = requests.post(url, headers=headers, json=data, timeout=15)  # 缩短超时
        response.raise_for_status()
        result = response.json()
        
        elapsed = time.time() - start_time
        print(f"⚡ MiniMax API 响应（耗时 {elapsed:.2f}秒）")
        
        # 解析响应
        choices = result.get("choices", [])
        if not choices:
            return type('MockMessage', (), {"content": "没有响应", "tool_calls": []})()
        
        message_data = choices[0].get("message", {})
        content = message_data.get("content", "")
        
        # 处理工具调用
        tool_calls = []
        if "function_call" in message_data:
            fc = message_data["function_call"]
            tool_call = type('MockToolCall', (), {
                "id": "call_0",
                "function": type('MockFunction', (), {
                    "name": fc["name"],
                    "arguments": fc.get("arguments", "{}")
                })()
            })()
            tool_calls.append(tool_call)
        
        return type('MockMessage', (), {
            "content": content if content else None,
            "tool_calls": tool_calls
        })()
        
    except Exception as e:
        print(f"[API 错误] {type(e).__name__}: {str(e)}")
        return f"抱歉，AI 服务暂时不可用：{str(e)}"


def process_command(text: str) -> str:
    """处理用户指令，使用 Function Calling
    
    参数:
        text: 用户输入的自然语言指令
    
    返回:
        str: AI 回复或执行结果
    """
    overall_start = time.time()
    
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text}
    ]

    max_iterations = 2  # 减少最大迭代次数，加快速度
    for iteration in range(max_iterations):
        print(f"\n[AI 推理] 第 {iteration + 1} 轮...")
        message = call_llm(messages, tools)

        # 如果没有工具调用，直接返回内容
        if not hasattr(message, "tool_calls") or not message.tool_calls:
            if isinstance(message, str):
                return message
            total_elapsed = time.time() - overall_start
            print(f"\n⏱️ 总处理时间：{total_elapsed:.2f}秒")
            return message.content if message and hasattr(message, "content") else "处理完成"

        # 执行工具调用
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = tool_call.function.arguments

            print(f"🔧 调用工具：{function_name}")
            
            if function_name in tool_functions:
                try:
                    args = json.loads(function_args) if function_args else {}
                    result = tool_functions[function_name](**args)
                    print(f"   结果：{result}")
                except Exception as e:
                    result = f"❌ 执行出错：{str(e)}"
                    print(f"   错误：{result}")
            else:
                result = f"❌ 未知工具：{function_name}"

            # 添加工具调用记录
            messages.append({
                "role": "assistant",
                "tool_calls": [{
                    "id": tool_call.id,
                    "function": {
                        "name": function_name,
                        "arguments": function_args
                    }
                }]
            })
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": result
            })

    total_elapsed = time.time() - overall_start
    print(f"\n⏱️ 总处理时间：{total_elapsed:.2f}秒")
    return "已执行操作，如需更多控制请继续指令"
