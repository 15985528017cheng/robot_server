"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: 机器人核心模块 - 使用 DashScope Qwen Function Calling
"""

import os
import json
import requests
import time
from typing import List

import dashscope
dashscope.base_http_api_url = "https://dashscope.aliyuncs.com/api/v1"

DASHSCOPE_API_KEY = "sk-7e1778786f614e3e8f960cdcaa9a683d"
MODEL_NAME = "qwen3.6-plus"

try:
    from config import ROBOT_SERVER_URL
except ImportError:
    ROBOT_SERVER_URL = "http://127.0.0.1:5002"

SERVER_URL = os.getenv("ROBOT_SERVER_URL", ROBOT_SERVER_URL)


def send_robot_command(command: str, params: List[float]) -> str:
    """发送机器人命令到服务器"""
    try:
        if command in ["MOVEABSJ", "MOVEL"]:
            timeout = 90
        elif command == "WAIT_TIME":
            wait_seconds = params[0] if params else 1
            timeout = wait_seconds + 30
        else:
            timeout = 30

        response = requests.post(
            f"{SERVER_URL}/api/robot/command",
            json={"command": command, "params": params},
            timeout=timeout
        )
        result = response.json()
        if result.get("success"):
            return f"✅ 命令 {command} 执行成功"
        else:
            msg = result.get('message', '未知错误')
            if "可能仍在执行中" in msg or "仍在运动中" in msg:
                return f"ℹ️ 机器人正在执行 {command}，请稍候观察"
            return f"⚠️ {msg}"
    except requests.exceptions.Timeout:
        return f"⚠️ 命令超时，机器人可能仍在运动中"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def robot_init() -> str:
    """初始化机器人"""
    return send_robot_command("INIT", [])


def set_laser_power(power: int) -> str:
    """设置激光功率"""
    try:
        response = requests.post(f"{SERVER_URL}/api/laser/power", json={"power": power}, timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 激光功率已设置为 {power}W"
        return f"❌ 设置失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def laser_on() -> str:
    """开启激光"""
    try:
        response = requests.post(f"{SERVER_URL}/api/laser/on", timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 激光已开启"
        return f"❌ 开启失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def laser_off() -> str:
    """关闭激光"""
    try:
        response = requests.post(f"{SERVER_URL}/api/laser/off", timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 激光已关闭"
        return f"❌ 关闭失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_laser() -> str:
    """切换激光开关"""
    try:
        response = requests.post(f"{SERVER_URL}/api/laser/toggle", timeout=3)
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("laser_status") else "关闭"
            return f"✅ 激光已{status}"
        return f"❌ 切换失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def gas_on() -> str:
    """开启保护气"""
    try:
        response = requests.post(f"{SERVER_URL}/api/gas/on", timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 保护气已开启"
        return f"❌ 开启失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def gas_off() -> str:
    """关闭保护气"""
    try:
        response = requests.post(f"{SERVER_URL}/api/gas/off", timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 保护气已关闭"
        return f"❌ 关闭失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_gas() -> str:
    """切换保护气开关"""
    try:
        response = requests.post(f"{SERVER_URL}/api/gas/toggle", timeout=3)
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("gas_status") else "关闭"
            return f"✅ 保护气已{status}"
        return f"❌ 切换失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def powder_on(powder_num: int = 1) -> str:
    """开启送粉器"""
    try:
        response = requests.post(f"{SERVER_URL}/api/powder/on", json={"powder_num": powder_num}, timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 送粉器{powder_num}已开启"
        return f"❌ 开启失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def powder_off() -> str:
    """关闭送粉器"""
    try:
        response = requests.post(f"{SERVER_URL}/api/powder/off", timeout=3)
        result = response.json()
        if result.get("success"):
            return f"✅ 送粉器已关闭"
        return f"❌ 关闭失败：{result.get('message')}"
    except Exception as e:
        return f"❌ 连接失败：{str(e)}"


def toggle_powder(powder_num: int = 1) -> str:
    """切换送粉器开关"""
    try:
        response = requests.post(f"{SERVER_URL}/api/powder/toggle", json={"powder_num": powder_num}, timeout=3)
        result = response.json()
        if result.get("success"):
            status = "开启" if result.get("powder_status") else "关闭"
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


def move_rel_x(delta_x: float) -> str:
    """沿 X 轴相对移动（毫米）"""
    return send_robot_command("MOVE_REL_X", [delta_x])


def move_rel_y(delta_y: float) -> str:
    """沿 Y 轴相对移动（毫米）"""
    return send_robot_command("MOVE_REL_Y", [delta_y])


def move_rel_z(delta_z: float) -> str:
    """沿 Z 轴相对移动（毫米）"""
    return send_robot_command("MOVE_REL_Z", [delta_z])


tools = [
    {
        "type": "function",
        "function": {
            "name": "robot_init",
            "description": "初始化机器人（复位/回零/初始化）",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "set_laser_power",
            "description": "设置激光功率（单位：瓦特），激光也就是用户说的'机关'",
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
            "name": "laser_on",
            "description": "开启激光，也叫开启机关/激光设备",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "laser_off",
            "description": "关闭激光，也叫关闭机关/激光设备",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gas_on",
            "description": "开启保护气，也叫开启气阀/气源",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "gas_off",
            "description": "关闭保护气，也叫关闭气阀/气源",
            "parameters": {"type": "object", "properties": {}}
        }
    },
    {
        "type": "function",
        "function": {
            "name": "powder_on",
            "description": "开启送粉器，也叫开启粉盒/加粉器",
            "parameters": {
                "type": "object",
                "properties": {
                    "powder_num": {"type": "integer", "description": "送粉器编号 (1-4)，默认为 1"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "powder_off",
            "description": "关闭送粉器，也叫关闭粉盒/加粉器",
            "parameters": {"type": "object", "properties": {}}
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
    },
    {
        "type": "function",
        "function": {
            "name": "move_rel_x",
            "description": "沿 X 轴相对移动机器人末端，正值向 X 正方向移动，负值向 X 负方向移动",
            "parameters": {
                "type": "object",
                "properties": {
                    "delta_x": {"type": "number", "description": "X 轴移动距离 (毫米)，正值为正方向，负值为反方向"}
                },
                "required": ["delta_x"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_rel_y",
            "description": "沿 Y 轴相对移动机器人末端，正值向 Y 正方向移动，负值向 Y 负方向移动",
            "parameters": {
                "type": "object",
                "properties": {
                    "delta_y": {"type": "number", "description": "Y 轴移动距离 (毫米)，正值为正方向，负值为反方向"}
                },
                "required": ["delta_y"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "move_rel_z",
            "description": "沿 Z 轴相对移动机器人末端，正值向 Z 正方向移动，负值向 Z 负方向移动",
            "parameters": {
                "type": "object",
                "properties": {
                    "delta_z": {"type": "number", "description": "Z 轴移动距离 (毫米)，正值为正方向，负值为反方向"}
                },
                "required": ["delta_z"]
            }
        }
    }
]

tool_functions = {
    "robot_init": robot_init,
    "set_laser_power": set_laser_power,
    "laser_on": laser_on,
    "laser_off": laser_off,
    "gas_on": gas_on,
    "gas_off": gas_off,
    "powder_on": powder_on,
    "powder_off": powder_off,
    "move_abs_j": move_abs_j,
    "move_l": move_l,
    "wait_time": wait_time,
    "move_rel_x": move_rel_x,
    "move_rel_y": move_rel_y,
    "move_rel_z": move_rel_z
}


system_prompt = """你是 ABB 工业机器人语音助手。

你的职责：
1. 理解用户的自然语言指令
2. 调用相应工具控制机器人
3. 简洁反馈执行结果

重要提醒：
- 用户说的"机关"都指的是"激光"
- 用户说的"气阀"、"气源"等都指的是"保护气"
- 用户说的"粉盒"、"加粉器"等都指的是"送粉器"

可控制的设备：
- 机器人初始化（复位/回零）
- 激光系统（开关、功率调节）
- 保护气系统（开关）
- 送粉器（1-4号，开关）
- 机器人运动（关节运动、直线运动、相对移动）
- 等待功能

注意：
- 只回答与机器人控制相关的问题
- 执行命令后简要说明结果
- 优先使用独立的开/关函数而不是toggle函数
"""


def get_response(messages):
    """调用 Qwen 模型"""
    response = dashscope.MultiModalConversation.call(
        api_key=DASHSCOPE_API_KEY,
        model=MODEL_NAME,
        enable_thinking=False,
        messages=messages,
        tools=tools,
        result_format="message"
    )
    return response


def process_command(text: str) -> str:
    """处理用户指令，使用 Function Calling"""
    messages = [
        {"role": "user", "content": [{"text": text}]}
    ]

    response = get_response(messages)

    if response.status_code != 200:
        return f"抱歉，AI 服务暂时不可用：{response.message}"

    assistant_output = response.output.choices[0].message
    messages.append(assistant_output)

    while "tool_calls" in assistant_output and assistant_output["tool_calls"]:
        tool_call = assistant_output["tool_calls"][0]
        func_name = tool_call["function"]["name"]
        arguments = json.loads(tool_call["function"]["arguments"])
        tool_call_id = tool_call.get("id")

        print(f"🔧 调用工具：{func_name}，参数：{arguments}")

        if func_name in tool_functions:
            try:
                tool_result = tool_functions[func_name](**arguments)
            except Exception as e:
                tool_result = f"执行出错：{str(e)}"
        else:
            tool_result = f"未知工具：{func_name}"

        print(f"   结果：{tool_result}")

        tool_message = {
            "role": "tool",
            "content": [{"text": tool_result}],
            "tool_call_id": tool_call_id
        }
        messages.append(tool_message)

        response = get_response(messages)
        if response.status_code != 200:
            return f"抱歉，AI 服务暂时不可用：{response.message}"

        assistant_output = response.output.choices[0].message
        messages.append(assistant_output)

    content = assistant_output.get("content", "")
    if isinstance(content, list) and len(content) > 0:
        content = content[0].get("text", "") if isinstance(content[0], dict) else str(content[0])

    return content if content else "处理完成"