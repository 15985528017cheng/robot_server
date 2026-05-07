"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: Robot Command Protocol - 机器人命令协议
对应原 C#代码中的 RobotCommand 枚举和 SendCommand 方法
"""

from enum import IntEnum
import struct
import socket
import asyncio
from typing import Optional, Tuple
from datetime import datetime


class RobotCommand(IntEnum):
    """机器人命令码定义（与机器人程序保持一致）"""
    INIT = 0           # 初始化
    MOVEABSJ = 1       # MoveAbsJ 运动指令
    LASER_ON = 2       # 激光开
    LASER_OFF = 3      # 激光关
    GAS_ON = 4         # 气开
    GAS_OFF = 5        # 气关
    POWDER_ON = 6      # 送粉开
    POWDER_OFF = 7     # 送粉关
    SET_POWER = 8      # 设置激光功率
    WAIT_TIME = 9      # 等待时间
    MOVEL = 10         # MoveL 指令
    MOVE_REL_X = 11    # 沿X轴相对移动
    MOVE_REL_Y = 12    # 沿Y轴相对移动
    MOVE_REL_Z = 13    # 沿Z轴相对移动


class CommandBuilder:
    """命令构建器 - 将命令转换为二进制数据"""
    
    @staticmethod
    def build_command(command: RobotCommand, *params) -> bytes:
        """
        构建发送数据
        格式：8 个 float (32 字节)
        [command, param1, param2, param3, param4, param5, param6, param7]
        """
        # 初始化 8 个 float 的数组
        send_data = [0.0] * 8
        send_data[0] = float(command)
        
        # 根据命令类型填充参数
        if command in [RobotCommand.INIT, RobotCommand.LASER_ON, 
                       RobotCommand.LASER_OFF, RobotCommand.GAS_ON,
                       RobotCommand.GAS_OFF, RobotCommand.POWDER_OFF]:
            # 无参数命令
            pass
            
        elif command in [RobotCommand.POWDER_ON, RobotCommand.SET_POWER,
                         RobotCommand.WAIT_TIME, RobotCommand.MOVE_REL_X,
                         RobotCommand.MOVE_REL_Y, RobotCommand.MOVE_REL_Z]:
            # 单参数命令
            if len(params) > 0:
                send_data[1] = float(params[0])
                
        elif command == RobotCommand.MOVEABSJ:
            # 6 轴驱动命令
            for i, param in enumerate(params[:6]):
                send_data[i + 1] = float(param)
                
        elif command == RobotCommand.MOVEL:
            # 直线驱动命令 (7 个参数)
            for i, param in enumerate(params[:7]):
                send_data[i + 1] = float(param)
        
        # 将 float 数组转换为字节数组 (每个 float 4 字节，共 32 字节)
        data = b''
        for value in send_data:
            data += struct.pack('<f', value)  # 小端序 float
            
        return data
    
    @staticmethod
    def parse_response(data: bytes) -> dict:
        """
        解析机器人响应数据
        对应原 C#的 ParseAxisDataABB 和 ParsePosDataABB 方法
        """
        if len(data) < 60:  # 至少需要 4 字节包头 + 14 个 float
            return {'success': False, 'message': '数据长度不足'}
        
        try:
            # 跳过 4 字节包头
            offset = 4
            
            # 解析 6 个轴角度 (索引 0-5)
            axis_data = {}
            for i in range(6):
                value = struct.unpack('<f', data[offset + i * 4:offset + i * 4 + 4])[0]
                axis_data[f'Axis{i + 1}'] = value
            
            # 解析 XYZ 坐标 (索引 6-8)
            pos_data = {}
            for i, name in enumerate(['X', 'Y', 'Z']):
                value = struct.unpack('<f', data[offset + (6 + i) * 4:offset + (6 + i) * 4 + 4])[0]
                pos_data[name] = value
            
            # 解析四元数 (索引 9-12)
            for i, name in enumerate(['Q1', 'Q2', 'Q3', 'Q4']):
                value = struct.unpack('<f', data[offset + (9 + i) * 4:offset + (9 + i) * 4 + 4])[0]
                pos_data[name] = value
            
            # 解析 Arrive 信号 (索引 13)
            arrive_signal = struct.unpack('<f', data[offset + 13 * 4:offset + 13 * 4 + 4])[0]
            pos_data['Arrive'] = arrive_signal
            
            # 解析 Complete 信号 (索引 14)
            complete_signal = struct.unpack('<f', data[offset + 14 * 4:offset + 14 * 4 + 4])[0] if len(data) >= 64 else 0
            
            return {
                'success': True,
                'axis_data': axis_data,
                'pos_data': pos_data,
                'arrive_signal': arrive_signal,
                'complete_signal': complete_signal,
                'is_complete': abs(complete_signal - 1.0) < 0.01
            }
            
        except Exception as e:
            return {'success': False, 'message': f'解析数据失败：{str(e)}'}


class RobotCommandSender:
    """
    机器人命令发送器 - 完整的命令发送与响应处理
    对应 C#中的 SendCommand 和 WaitForClientResponse 方法
    """
    
    def __init__(self, client_socket: socket.socket):
        """
        初始化命令发送器
        
        Args:
            client_socket: 已连接的机器人 Socket 客户端
        """
        self.client = client_socket
    
    async def send_command(self, command: RobotCommand, *params) -> bool:
        """
        发送命令到机器人并等待响应
        
        Args:
            command: 机器人命令码
            *params: 命令参数
            
        Returns:
            bool: 是否成功完成
        """
        if self.client is None or not self.client.getpeername():
            print(f"{self._get_timestamp()} 错误：机器人未连接")
            return False
        
        try:
            # 1. 构建命令数据
            command_data = CommandBuilder.build_command(command, *params)
            
            # 2. 发送数据
            self.client.send(command_data)
            print(f"{self._get_timestamp()} 发送命令：{COMMAND_NAMES.get(command, 'UNKNOWN')}")
            
            # 3. 等待响应
            return await self.wait_for_response()
            
        except Exception as e:
            print(f"{self._get_timestamp()} 发送命令失败：{str(e)}")
            return False
    
    async def wait_for_response(self) -> bool:
        """
        等待并解析机器人响应
        
        Returns:
            bool: 是否收到完成信号
        """
        buffer_size = 1024
        buffer = bytearray(buffer_size)
        
        try:
            # 异步接收数据
            bytes_received = await asyncio.get_event_loop().sock_recv(
                self.client, 
                buffer
            )
            
            if bytes_received == 0:
                print(f"{self._get_timestamp()} 连接已断开")
                return False
            
            # 转换为 bytes
            received_data = bytes(buffer[:bytes_received])
            received_str = received_data.decode('utf-8', errors='ignore')
            
            # 检查包头和包尾（类似 C#的"<ABB"和"ABB>"）
            if received_str.startswith("<ABB") and received_str.endswith("ABB>"):
                # 解析数据
                result = CommandBuilder.parse_response(received_data)
                
                if not result['success']:
                    print(f"{self._get_timestamp()} {result['message']}")
                    return False
                
                axis_data = result['axis_data']
                pos_data = result['pos_data']
                complete_signal = result['complete_signal']
                
                # 如果 completeSignal 为 1，表示完成
                if result['is_complete']:
                    print(f"{self._get_timestamp()} 收到完成信号，completeSignal={complete_signal}")
                    
                    # 提取 6 轴角度数据
                    angles = [
                        axis_data['Axis1'], axis_data['Axis2'], axis_data['Axis3'],
                        axis_data['Axis4'], axis_data['Axis5'], axis_data['Axis6']
                    ]
                    
                    # TODO: 这里可以调用 OCC 工具类更新机器人姿态
                    # 对应 C#中的 OCCUtility.ConvertAngleToCompose 和 PlaceRobotWithCompose
                    print(f"{self._get_timestamp()} 轴角度：{angles}")
                    
                    return True
                else:
                    print(f"{self._get_timestamp()} 收到响应但未完成，completeSignal={complete_signal}")
                    return False
            else:
                print(f"{self._get_timestamp()} 收到无效数据包：{received_str[:50]}")
                return False
                
        except socket.timeout:
            print(f"{self._get_timestamp()} 等待响应超时")
            return False
        except Exception as e:
            print(f"{self._get_timestamp()} 接收数据失败：{str(e)}")
            return False
    
    def _get_timestamp(self) -> str:
        """获取时间戳字符串"""
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
    
    # ========== 便捷命令方法 ==========
    # 对应 C#中的各个按钮点击事件
    
    async def set_laser_power(self, power: int) -> bool:
        """设置激光功率"""
        return await self.send_command(RobotCommand.SET_POWER, power)
    
    async def laser_on(self) -> bool:
        """开启激光"""
        return await self.send_command(RobotCommand.LASER_ON)
    
    async def laser_off(self) -> bool:
        """关闭激光"""
        return await self.send_command(RobotCommand.LASER_OFF)
    
    async def gas_on(self) -> bool:
        """开启保护气"""
        return await self.send_command(RobotCommand.GAS_ON)
    
    async def gas_off(self) -> bool:
        """关闭保护气"""
        return await self.send_command(RobotCommand.GAS_OFF)
    
    async def powder_on(self, powder_num: int) -> bool:
        """
        开启送粉器
        
        Args:
            powder_num: 送粉器编号 (1-4)
        """
        if powder_num not in [1, 2, 3, 4]:
            print(f"{self._get_timestamp()} 错误：送粉器编号必须在 1-4 之间")
            return False
        return await self.send_command(RobotCommand.POWDER_ON, powder_num)
    
    async def powder_off(self) -> bool:
        """关闭送粉器"""
        return await self.send_command(RobotCommand.POWDER_OFF)
    
    async def move_abs_j(self, j1: float, j2: float, j3: float, 
                         j4: float, j5: float, j6: float) -> bool:
        """
        绝对关节运动
        
        Args:
            j1-j6: 6 个轴的角度值（度）
        """
        return await self.send_command(RobotCommand.MOVEABSJ, j1, j2, j3, j4, j5, j6)
    
    async def move_l(self, x: float, y: float, z: float,
                     q1: float, q2: float, q3: float, q4: float) -> bool:
        """
        直线运动
        
        Args:
            x, y, z: TCP 目标位置坐标 (mm)
            q1-q4: 四元数表示的姿态
        """
        return await self.send_command(RobotCommand.MOVEL, x, y, z, q1, q2, q3, q4)
    
    async def wait_time(self, seconds: float) -> bool:
        """
        等待指定时间
        
        Args:
            seconds: 等待时间（秒）
        """
        return await self.send_command(RobotCommand.WAIT_TIME, seconds)
    
    async def init_robot(self) -> bool:
        """初始化机器人"""
        return await self.send_command(RobotCommand.INIT)

    async def move_rel_x(self, distance: float) -> bool:
        """沿X轴相对移动"""
        return await self.send_command(RobotCommand.MOVE_REL_X, distance)

    async def move_rel_y(self, distance: float) -> bool:
        """沿Y轴相对移动"""
        return await self.send_command(RobotCommand.MOVE_REL_Y, distance)

    async def move_rel_z(self, distance: float) -> bool:
        """沿Z轴相对移动"""
        return await self.send_command(RobotCommand.MOVE_REL_Z, distance)


# 命令名称映射
COMMAND_NAMES = {
    RobotCommand.INIT: '初始化',
    RobotCommand.MOVEABSJ: '关节运动',
    RobotCommand.LASER_ON: '激光开',
    RobotCommand.LASER_OFF: '激光关',
    RobotCommand.GAS_ON: '保护气开',
    RobotCommand.GAS_OFF: '保护气关',
    RobotCommand.POWDER_ON: '送粉开',
    RobotCommand.POWDER_OFF: '送粉关',
    RobotCommand.SET_POWER: '设置激光功率',
    RobotCommand.WAIT_TIME: '等待时间',
    RobotCommand.MOVEL: '直线运动',
    RobotCommand.MOVE_REL_X: 'X轴相对移动',
    RobotCommand.MOVE_REL_Y: 'Y轴相对移动',
    RobotCommand.MOVE_REL_Z: 'Z轴相对移动'
}


# ==================== 使用示例 ====================
"""
# 完整的工作流程示例（对应 C#中的 btnSetLaserPower_Click 等方法）

async def control_robot():
    # 假设已经建立了 Socket 连接
    client_socket = ...  # 已连接的 socket
    
    # 创建命令发送器
    sender = RobotCommandSender(client_socket)
    
    # 示例 1: 设置激光功率并开启
    success = await sender.set_laser_power(3000)
    if success:
        await asyncio.sleep(0.2)  # 短暂延迟
        success = await sender.laser_on()
    
    # 示例 2: 关节运动
    await sender.move_abs_j(0, 45, -30, 0, 15, 0)
    
    # 示例 3: 直线运动
    await sender.move_l(500.0, 300.0, 200.0, 0.7071, 0, 0, 0.7071)
    
    # 示例 4: 完整工艺流程（遵循启停顺序）
    # 开启顺序：功率→气体→送粉→激光
    await sender.set_laser_power(3000)
    await asyncio.sleep(0.2)
    await sender.gas_on()
    await asyncio.sleep(0.2)
    await sender.powder_on(1)
    await asyncio.sleep(0.2)
    await sender.laser_on()
    
    # ... 执行加工任务 ...
    
    # 关闭顺序：激光→送粉→气体
    await sender.laser_off()
    await asyncio.sleep(0.2)
    await sender.powder_off()
    await asyncio.sleep(0.2)
    await sender.gas_off()
"""
