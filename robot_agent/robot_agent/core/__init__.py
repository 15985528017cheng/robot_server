"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: LangChain 机器人智能体 - 使用 MiniMax Function Calling
"""

# 核心机器人代理模块
__all__ = [
    "process_command",
    "process_command_local",
    "call_llm",
    "send_robot_command",
    "set_laser_power",
    "toggle_laser",
    "toggle_gas",
    "toggle_powder",
    "move_abs_j",
    "move_l",
    "wait_time",
    "tools",
    "tool_functions",
    "system_prompt",
]

import os
import json
import requests
from pydantic import BaseModel, Field
from typing import Type, Optional, List, Any

# 导入配置文件
try:
    from config import ROBOT_SERVER_URL
except ImportError:
    ROBOT_SERVER_URL = "http://127.0.0.1:5002"

# MiniMax API Key 和模型
MINIMAX_API_KEY = os.getenv("MINIMAX_API_KEY", "sk-cp-eZHGiDCWsojPHXV9lpPKYgUvZkhfMgbVgmSe5KtaOB5Re68T1dzirPkpITwYAMxsEQA_AMkgAWp-ZVvpk422NqPSfL-z3F0wcnOAHCBgZQYT1wrToOQLmso")
MODEL_NAME = "MiniMax-M2.7"

# 机器人控制服务器 URL
SERVER_URL = os.getenv("ROBOT_SERVER_URL", ROBOT_SERVER_URL)


class StopServerInput(BaseModel):
    pass


class RobotCommandInput(BaseModel):
    command: str = Field(
        description="机器人命令类型：INIT, MOVEABSJ, MOVEL, LASER_ON, LASER_OFF, GAS_ON, GAS_OFF, POWDER_ON, POWDER_OFF, SET_POWER, WAIT_TIME"
    )
    params: List[float] = Field(default_factory=list, description="命令参数数组")


class SetLaserPowerInput(BaseModel):
    power: int = Field(default=3000, description="激光功率值")


class ToggleLaserInput(BaseModel):
    pass


class ToggleGasInput(BaseModel):
    pass


class TogglePowderInput(BaseModel):
    powder_num: int = Field(default=1, description="送粉器编号 (1-4)")


class MoveAbsJInput(BaseModel):
    j1: float = Field(description="第 1 轴角度 (度)")
    j2: float = Field(description="第 2 轴角度 (度)")
    j3: float = Field(description="第 3 轴角度 (度)")
    j4: float = Field(description="第 4 轴角度 (度)")
    j5: float = Field(description="第 5 轴角度 (度)")
    j6: float = Field(description="第 6 轴角度 (度)")


class MoveLInput(BaseModel):
    x: float = Field(description="X 坐标 (mm)")
    y: float = Field(description="Y 坐标 (mm)")
    z: float = Field(description="Z 坐标 (mm)")
    q1: float = Field(description="四元数 Q1")
    q2: float = Field(description="四元数 Q2")
    q3: float = Field(description="四元数 Q3")
    q4: float = Field(description="四元数 Q4")


class WaitTimeInput(BaseModel):
    seconds: float = Field(description="等待时间 (秒)")


def send_robot_command(command: str, params: List[float]) -> str:
    """发送机器人命令"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/robot/command",
            json={"command": command, "params": params},
            timeout=10,
        )
        result = response.json()
        if result.get("success"):
            return f"命令 {command} 执行成功"
        return f"命令执行失败：{result.get('message')}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def set_laser_power(power: int) -> str:
    """设置激光功率"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/laser/power", json={"power": power}, timeout=5
        )
        result = response.json()
        if result.get("success"):
            return f"激光功率已设置为 {power}"
        return f"设置失败：{result.get('message')}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def toggle_laser() -> str:
    """切换激光开关"""
    try:
        response = requests.post(f"{SERVER_URL}/api/laser/toggle", timeout=5)
        result = response.json()
        if result.get("success"):
            return "激光已切换"
        return f"切换失败：{result.get('message')}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def toggle_gas() -> str:
    """切换保护气开关"""
    try:
        response = requests.post(f"{SERVER_URL}/api/gas/toggle", timeout=5)
        result = response.json()
        if result.get("success"):
            return "保护气已切换"
        return f"切换失败：{result.get('message')}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def toggle_powder(powder_num: int = 1) -> str:
    """切换送粉器开关"""
    try:
        response = requests.post(
            f"{SERVER_URL}/api/powder/toggle",
            json={"powder_num": powder_num},
            timeout=5,
        )
        result = response.json()
        if result.get("success"):
            return f"送粉器{powder_num}已切换"
        return f"切换失败：{result.get('message')}"
    except Exception as e:
        return f"连接失败：{str(e)}"


def move_abs_j(j1: float, j2: float, j3: float, j4: float, j5: float, j6: float) -> str:
    """绝对关节运动"""
    return send_robot_command("MOVEABSJ", [j1, j2, j3, j4, j5, j6])


def move_l(
    x: float, y: float, z: float, q1: float, q2: float, q3: float, q4: float
) -> str:
    """直线运动"""
    return send_robot_command("MOVEL", [x, y, z, q1, q2, q3, q4])


def wait_time(seconds: float) -> str:
    """等待时间"""
    return send_robot_command("WAIT_TIME", [seconds])


tools = [
    {
        "type": "function",
        "function": {
            "name": "set_laser_power",
            "description": "设置激光功率",
            "parameters": {
                "type": "object",
                "properties": {
                    "power": {"type": "integer", "description": "激光功率值"}
                },
            },
            "required": ["power"],
        },
    },
    {
        "type": "function",
        "function": {
            "name": "toggle_laser",
            "description": "开启或关闭激光",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "toggle_gas",
            "description": "开启或关闭保护气",
            "parameters": {"type": "object", "properties": {}},
        },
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
                        "default": 1,
                        "description": "送粉器编号 (1-4)",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_abs_j",
            "description": "绝对关节运动，控制机器人 6 个轴的角度",
            "parameters": {
                "type": "object",
                "properties": {
                    "j1": {"type": "number", "description": "第 1 轴角度 (度)"},
                    "j2": {"type": "number", "description": "第 2 轴角度 (度)"},
                    "j3": {"type": "number", "description": "第 3 轴角度 (度)"},
                    "j4": {"type": "number", "description": "第 4 轴角度 (度)"},
                    "j5": {"type": "number", "description": "第 5 轴角度 (度)"},
                    "j6": {"type": "number", "description": "第 6 轴角度 (度)"},
                },
                "required": ["j1", "j2", "j3", "j4", "j5", "j6"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "move_l",
            "description": "直线运动，控制机器人末端以直线方式移动到目标位置",
            "parameters": {
                "type": "object",
                "properties": {
                    "x": {"type": "number", "description": "X 坐标 (mm)"},
                    "y": {"type": "number", "description": "Y 坐标 (mm)"},
                    "z": {"type": "number", "description": "Z 坐标 (mm)"},
                    "q1": {"type": "number", "description": "四元数 Q1"},
                    "q2": {"type": "number", "description": "四元数 Q2"},
                    "q3": {"type": "number", "description": "四元数 Q3"},
                    "q4": {"type": "number", "description": "四元数 Q4"},
                },
                "required": ["x", "y", "z", "q1", "q2", "q3", "q4"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "wait_time",
            "description": "等待指定时间",
            "parameters": {
                "type": "object",
                "properties": {
                    "seconds": {"type": "number", "description": "等待时间 (秒)"}
                },
                "required": ["seconds"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "send_robot_command",
            "description": "发送通用机器人命令",
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {"type": "string", "description": "命令类型"},
                    "params": {
                        "type": "array",
                        "items": {"type": "number"},
                        "description": "命令参数",
                    },
                },
                "required": ["command"],
            },
        },
    },
]

tool_functions = {
    "set_laser_power": set_laser_power,
    "toggle_laser": toggle_laser,
    "toggle_gas": toggle_gas,
    "toggle_powder": toggle_powder,
    "move_abs_j": move_abs_j,
    "move_l": move_l,
    "wait_time": wait_time,
    "send_robot_command": send_robot_command,
}


system_prompt = """你是 ABB 机器人语音助手，你的职责是：

1. **机器人控制**：通过调用相关工具来控制机器人执行各种操作
2. **意图理解**：理解用户的自然语言指令，转换为具体的机器人动作
3. **设备控制**：可以控制激光、保护气、送粉器、机器人运动等


当用户发送控制指令时，你需要：
1. 理解用户意图
2. 调用相应的工具执行
3. 反馈执行结果

注意：服务器管理 (启动/停止) 由其他服务负责，不在你的职责范围内。
"""


def call_llm(messages: list, tools: list = None):
    """调用 MiniMax 大模型"""
    try:
        # 构建请求体
        payload = {
            "model": MODEL_NAME,
            "messages": messages
        }
        
        if tools:
            # MiniMax tools 格式通常与 OpenAI 兼容
            payload["tools"] = tools
            
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {MINIMAX_API_KEY}"
        }
        
        # MiniMax API 端点
        api_url = "https://api.minimaxi.com/v1/text/chatcompletion_v2"
        
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=30
        )
        response.raise_for_status()
        result = response.json()
        
        # 构建类似 OpenAI 格式的返回
        class MockMessage:
            def __init__(self, content=None, tool_calls=None):
                self.content = content
                self.tool_calls = tool_calls or []
        
        class MockToolCall:
            def __init__(self, id, name, arguments):
                self.id = id
                self.function = MockFunction(name, arguments)
        
        class MockFunction:
            def __init__(self, name, arguments):
                self.name = name
                self.arguments = arguments
        
        # 解析 MiniMax 响应
        # 假设返回结构类似：{"choices": [{"message": {"content": "...", "tool_calls": [...]}}]}
        choices = result.get("choices", [])
        if not choices:
            return MockMessage(content="无响应内容")
            
        message_data = choices[0].get("message", {})
        text_content = message_data.get("content")
        tool_calls = []
        
        raw_tool_calls = message_data.get("tool_calls", [])
        for i, tc in enumerate(raw_tool_calls):
            func_data = tc.get("function", {})
            name = func_data.get("name", "")
            arguments = func_data.get("arguments", "{}")
            # 确保 arguments 是字符串
            if isinstance(arguments, dict):
                arguments = json.dumps(arguments)
            
            tool_id = tc.get("id", f"call_{i}")
            tool_calls.append(MockToolCall(tool_id, name, arguments))
            
        return MockMessage(content=text_content, tool_calls=tool_calls)
        
    except Exception as e:
        error_msg = str(e).lower()
        original_msg = str(e)
        print(f"[API 错误] {type(e).__name__}: {str(e)}")
        if "connection" in error_msg or "timeout" in error_msg:
            return f"抱歉，网络连接出现问题：{str(e)}"
        elif "authentication" in error_msg or "api key" in error_msg or "401" in original_msg:
            return f"抱歉，服务认证失败：{str(e)}"
        elif "429" in original_msg or "quota" in error_msg or "resource_exhausted" in error_msg:
            return f"抱歉，API 配额已超限：{str(e)}"
        else:
            return f"抱歉，服务暂时不可用：{str(e)}"


def process_command(text: str) -> str:
    """处理用户指令，使用 Function Calling"""
    messages: list = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": text},
    ]

    max_iterations = 5
    for _ in range(max_iterations):
        message = call_llm(messages, tools)

        if (
            message is None
            or not hasattr(message, "tool_calls")
            or not message.tool_calls
        ):
            if isinstance(message, str):
                return message
            return (
                message.content
                if message and hasattr(message, "content")
                else "处理完成"
            )

        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            function_args = tool_call.function.arguments

            if function_name in tool_functions:
                try:
                    import json

                    args = json.loads(function_args) if function_args else {}
                    result = tool_functions[function_name](**args)
                except Exception as e:
                    result = f"执行出错：{str(e)}"
            else:
                result = f"未知工具：{function_name}"

            messages.append(
                {
                    "role": "assistant",
                    "tool_calls": [
                        {
                            "id": tool_call.id,
                            "function": {
                                "name": function_name,
                                "arguments": function_args,
                            },
                        }
                    ],
                }
            )
            messages.append(
                {"role": "tool", "tool_call_id": tool_call.id, "content": result}
            )

    return "已执行多次操作，如需更多控制请继续指令"


def process_command_local(text: str) -> str:
    """本地规则处理 - 当 LLM 不可用时使用简单关键词匹配"""
    import re
    
    text_lower = text.lower().strip()
    print(f"[离线模式] 收到指令：{text}")
    
    # 激光控制 - 开
    if any(kw in text_lower for kw in ["打开激光", "开启激光", "启动激光", "开激光", "激光 on", "laser on"]):
        print(f"[离线模式] 匹配：打开激光")
        return toggle_laser()
    
    # 激光控制 - 关
    if any(kw in text_lower for kw in ["关闭激光", "关掉激光", "停止激光", "关激光", "激光 off", "laser off"]):
        print(f"[离线模式] 匹配：关闭激光")
        return toggle_laser()
    
    # 激光功率设置
    if "激光" in text and any(kw in text for kw in ["功率", "power", "设置"]):
        numbers = re.findall(r'\d+', text)
        if numbers:
            print(f"[离线模式] 匹配：设置激光功率 {numbers[0]}")
            return set_laser_power(int(numbers[0]))
        return set_laser_power(3000)
    
    # 保护气控制
    if "气" in text or "gas" in text_lower:
        if any(kw in text_lower for kw in ["打开", "开启", "启动", "开", "on"]):
            print(f"[离线模式] 匹配：打开保护气")
            return toggle_gas()
        if any(kw in text_lower for kw in ["关闭", "关掉", "停止", "关", "off"]):
            print(f"[离线模式] 匹配：关闭保护气")
            return toggle_gas()
    
    # 送粉器控制
    if "粉" in text or "powder" in text_lower:
        if any(kw in text_lower for kw in ["打开", "开启", "启动", "开", "on"]):
            print(f"[离线模式] 匹配：打开送粉器")
            return toggle_powder()
        if any(kw in text_lower for kw in ["关闭", "关掉", "停止", "关", "off"]):
            print(f"[离线模式] 匹配：关闭送粉器")
            return toggle_powder()
    
    # 机器人运动 - 简单指令
    if any(kw in text_lower for kw in ["前进", "向前", "forward"]):
        print(f"[离线模式] 匹配：前进")
        return send_robot_command("MOVEL", [100, 0, 0, 1, 0, 0, 0])
    if any(kw in text_lower for kw in ["后退", "向后", "backward", "back"]):
        print(f"[离线模式] 匹配：后退")
        return send_robot_command("MOVEL", [-100, 0, 0, 1, 0, 0, 0])
    if any(kw in text_lower for kw in ["左", "left"]):
        print(f"[离线模式] 匹配：左移")
        return send_robot_command("MOVEL", [0, 100, 0, 1, 0, 0, 0])
    if any(kw in text_lower for kw in ["右", "right"]):
        print(f"[离线模式] 匹配：右移")
        return send_robot_command("MOVEL", [0, -100, 0, 1, 0, 0, 0])
    if any(kw in text_lower for kw in ["上", "上升", "up"]):
        print(f"[离线模式] 匹配：上升")
        return send_robot_command("MOVEL", [0, 0, 100, 1, 0, 0, 0])
    if any(kw in text_lower for kw in ["下", "下降", "down"]):
        print(f"[离线模式] 匹配：下降")
        return send_robot_command("MOVEL", [0, 0, -100, 1, 0, 0, 0])
    
    # 初始化
    if any(kw in text_lower for kw in ["初始化", "复位", "回零", "init", "home"]):
        print(f"[离线模式] 匹配：初始化")
        return send_robot_command("INIT", [])
    
    # 等待
    if any(kw in text_lower for kw in ["等待", "wait", "暂停", "停一下"]):
        numbers = re.findall(r'\d+', text)
        seconds = float(numbers[0]) if numbers else 1.0
        print(f"[离线模式] 匹配：等待 {seconds} 秒")
        return wait_time(seconds)
    
    # 默认回复
    print(f"[离线模式] 未能识别指令")
    return "（离线模式）收到指令，但未能识别具体操作。可用指令：开关激光/保护气/送粉器、设置激光功率、前进/后退/左右移动、初始化、等待、暂停。"
