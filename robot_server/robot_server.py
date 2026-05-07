"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: Robot TCP Server - TCP服务器
对应原C#代码中的Socket通信部分
"""

import socket
import threading
import time
from typing import Optional, Dict
from robot_commands import CommandBuilder, RobotCommand, COMMAND_NAMES


class RobotTCPServer:
    """机器人TCP服务器"""
    
    def __init__(self, host: str, port: int, socketio):
        self.host = host
        self.port = port
        self.socketio = socketio
        
        self.server_socket: Optional[socket.socket] = None
        self.client_socket: Optional[socket.socket] = None
        self.client_address: Optional[tuple] = None
        
        self.is_running = False
        self.listen_thread: Optional[threading.Thread] = None
        self.receive_thread: Optional[threading.Thread] = None
        
        self.connected_clients: Dict[str, socket.socket] = {}
        self.lock = threading.Lock()
        self.client_lock = threading.Lock()
        
    def start(self):
        """启动服务器"""
        try:
            # 创建Socket
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            # 绑定地址
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(10)
            
            self.is_running = True
            
            # 启动监听线程
            self.listen_thread = threading.Thread(target=self._listen_for_clients)
            self.listen_thread.daemon = True
            self.listen_thread.start()
            
            self._log_message(f'服务器已启动，监听 {self.host}:{self.port}')
            
        except Exception as e:
            raise Exception(f'启动服务器失败: {str(e)}')
    
    def stop(self):
        """停止服务器"""
        self.is_running = False
        
        # 关闭所有客户端连接
        with self.lock:
            for client_id, client_sock in self.connected_clients.items():
                try:
                    client_sock.shutdown(socket.SHUT_RDWR)
                    client_sock.close()
                except:
                    pass
            self.connected_clients.clear()
        
        # 关闭主客户端连接
        if self.client_socket:
            try:
                self.client_socket.close()
            except:
                pass
            self.client_socket = None
        
        # 关闭服务器Socket
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
            self.server_socket = None
        
        self._log_message('服务器已关闭，所有客户端已断开连接')
    
    def _listen_for_clients(self):
        """监听客户端连接"""
        while self.is_running:
            try:
                self.server_socket.settimeout(1.0)  # 1秒超时，允许检查is_running
                try:
                    client_sock, client_addr = self.server_socket.accept()
                except socket.timeout:
                    continue
                
                client_id = f'{client_addr[0]}:{client_addr[1]}'
                
                with self.lock:
                    self.connected_clients[client_id] = client_sock
                    self.client_socket = client_sock
                    self.client_address = client_addr
                
                self._log_message(f'客户端 {client_id} 已连接')
                self._emit_client_list()
                
                # 启动接收线程
                self.receive_thread = threading.Thread(
                    target=self._receive_data, 
                    args=(client_sock, client_id)
                )
                self.receive_thread.daemon = True
                self.receive_thread.start()
                
            except Exception as e:
                if self.is_running:
                    self._log_message(f'接受连接时发生错误: {str(e)}')
    
    def _receive_data(self, client_sock: socket.socket, client_id: str):
        """接收客户端数据"""
        while self.is_running:
            try:
                with self.client_lock:
                    client_sock.settimeout(1.0)
                    data = client_sock.recv(1024)
                
                if not data:
                    # 客户端断开
                    self._handle_client_disconnect(client_id)
                    break
                
                # 解析数据
                result = CommandBuilder.parse_response(data)
                
                if result.get('success'):
                    self._log_message(f'收到来自 {client_id} 的数据')
                    self.socketio.emit('robot_data', {
                        'client_id': client_id,
                        'axis_data': result.get('axis_data'),
                        'pos_data': result.get('pos_data'),
                        'complete_signal': result.get('complete_signal'),
                        'is_complete': result.get('is_complete')
                    })
                
            except socket.timeout:
                continue
            except Exception as e:
                if self.is_running:
                    self._log_message(f'接收数据错误: {str(e)}')
                break
    
    def _handle_client_disconnect(self, client_id: str):
        """处理客户端断开"""
        with self.lock:
            if client_id in self.connected_clients:
                del self.connected_clients[client_id]
        
        self._log_message(f'客户端 {client_id} 已断开')
        self._emit_client_list()
        
        if self.client_socket and self.client_address and f'{self.client_address[0]}:{self.client_address[1]}' == client_id:
            self.client_socket = None
            self.client_address = None
    
    def send_command(self, command: RobotCommand, *params, wait_response: bool = True, timeout: float = None) -> dict:
        """
        发送命令到机器人
        对应原C#的SendCommand方法
        
        参数:
            command: 机器人命令
            *params: 命令参数
            wait_response: 是否等待响应
            timeout: 超时时间（秒），None 则根据命令类型自动设置
        """
        if not self.client_socket:
            return {'success': False, 'message': '机器人未连接'}
        
        # 根据命令类型自动设置超时时间
        if timeout is None:
            if command in [RobotCommand.MOVEABSJ, RobotCommand.MOVEL,
                           RobotCommand.MOVE_REL_X, RobotCommand.MOVE_REL_Y,
                           RobotCommand.MOVE_REL_Z]:
                timeout = 60.0  # 运动命令：设置为 1 分钟
            elif command == RobotCommand.WAIT_TIME:
                # 等待命令：根据等待时间动态设置
                wait_seconds = params[0] if params else 1
                timeout = wait_seconds + 20.0  # 增加缓冲时间
            else:
                timeout = 30.0  # 其他命令：默认 30 秒
        
        try:
            # 构建命令数据
            data = CommandBuilder.build_command(command, *params)
            
            # 发送数据
            with self.client_lock:
                self.client_socket.send(data)
            
            command_name = COMMAND_NAMES.get(command, f'命令{command}')
            self._log_message(f'发送命令: {command_name} (超时: {timeout}s)')
            
            if wait_response:
                # 等待响应
                return self._wait_for_response(timeout)
            else:
                return {'success': True, 'message': f'命令 {command_name} 已发送'}
                
        except Exception as e:
            return {'success': False, 'message': f'发送命令失败: {str(e)}'}

    def _wait_for_response(self, timeout: float) -> dict:
        """等待机器人响应（只等待完成信号，忽略中间状态）"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                with self.client_lock:
                    self.client_socket.settimeout(0.5)
                    data = self.client_socket.recv(1024)
                
                if data:
                    result = CommandBuilder.parse_response(data)
                    
                    if result.get('success'):
                        complete_signal = result.get('complete_signal', 0)
                        
                        # 只关心是否完成，忽略中间状态
                        if result.get('is_complete'):
                            self._log_message(f'✅ 收到完成信号 (complete_signal={complete_signal:.2f})')
                            return {'success': True, 'message': '操作完成', 'data': result}
                        else:
                            # 调试信息：显示当前进度（每 5 秒打印一次）
                            elapsed = time.time() - start_time
                            if int(elapsed) % 5 == 0 and int(elapsed * 10) % 10 == 0:
                                self._log_message(f'⏳ 运动中... complete_signal={complete_signal:.2f} ({elapsed:.1f}s)')
                            # 继续等待，不返回
                            
            except socket.timeout:
                continue
            except Exception as e:
                return {'success': False, 'message': f'接收响应失败: {str(e)}'}
        
        # 超时仍未完成
        return {'success': False, 'message': f'等待响应超时（{timeout}秒），但机器人可能仍在执行中'}

    def _log_message(self, message: str):
        """记录日志并通过WebSocket发送"""
        timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
        log_entry = f'[{timestamp}] {message}'
        print(log_entry)
        
        if self.socketio:
            self.socketio.emit('log_message', {'message': log_entry})
    
    def _emit_client_list(self):
        """发送客户端列表更新"""
        with self.lock:
            client_list = list(self.connected_clients.keys())
        
        if self.socketio:
            self.socketio.emit('client_list', {'clients': client_list})
    
    def is_client_connected(self) -> bool:
        """检查是否有客户端连接"""
        return self.client_socket is not None