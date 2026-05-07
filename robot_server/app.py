"""
Author: Xuecheng Liu
Email: xuecheng.liu@nio.com
Description: Flask Robot Control Server - 机器人控制服务器
"""

from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import json
from robot_server import RobotTCPServer
from robot_commands import RobotCommand

app = Flask(__name__)
app.config['SECRET_KEY'] = 'robot-control-secret-key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading', ping_timeout=60, ping_interval=25)

# 全局状态
server_status = {
    'is_running': False,
    'local_ip': '127.0.0.1',
    'local_port': 5003,
    'connected_clients': [],
    'laser_power': 3000,
    'powder_num': 1,
    'wait_time': 2.0,
    'laser_on': False,
    'gas_on': False,
    'powder_on': False
}

# TCP服务器实例
tcp_server = None


@app.route('/')
def index():
    """主页面"""
    return render_template('index.html')


# ==================== HTTP API接口 ====================

@app.route('/api/server/start', methods=['POST'])
def start_server():
    """启动TCP服务器"""
    global tcp_server, server_status
    
    if server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器已在运行'})
    
    data = request.get_json() or {}
    ip = data.get('ip', '127.0.0.1')
    port = int(data.get('port', 5003))
    
    try:
        tcp_server = RobotTCPServer(ip, port, socketio)
        tcp_server.start()
        
        server_status['is_running'] = True
        server_status['local_ip'] = ip
        server_status['local_port'] = port
        
        socketio.emit('server_status', server_status)
        return jsonify({'success': True, 'message': f'服务器已启动，监听 {ip}:{port}'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'启动失败: {str(e)}'})


@app.route('/api/server/stop', methods=['POST'])
def stop_server():
    """停止TCP服务器"""
    global tcp_server, server_status
    
    if not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    try:
        if tcp_server:
            tcp_server.stop()
            tcp_server = None
        
        server_status['is_running'] = False
        server_status['connected_clients'] = []
        
        socketio.emit('server_status', server_status)
        return jsonify({'success': True, 'message': '服务器已关闭'})
    except Exception as e:
        return jsonify({'success': False, 'message': f'关闭失败: {str(e)}'})


@app.route('/api/server/status', methods=['GET'])
def get_status():
    """获取服务器状态"""
    return jsonify(server_status)


@app.route('/api/robot/command', methods=['POST'])
def send_command():
    """发送机器人命令"""
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    data = request.get_json()
    command_type = data.get('command')
    params = data.get('params', [])
    
    try:
        # 映射命令字符串到枚举
        command_map = {
            'INIT': RobotCommand.INIT,
            'MOVEABSJ': RobotCommand.MOVEABSJ,
            'LASER_ON': RobotCommand.LASER_ON,
            'LASER_OFF': RobotCommand.LASER_OFF,
            'GAS_ON': RobotCommand.GAS_ON,
            'GAS_OFF': RobotCommand.GAS_OFF,
            'POWDER_ON': RobotCommand.POWDER_ON,
            'POWDER_OFF': RobotCommand.POWDER_OFF,
            'SET_POWER': RobotCommand.SET_POWER,
            'WAIT_TIME': RobotCommand.WAIT_TIME,
            'MOVEL': RobotCommand.MOVEL,
            'MOVE_REL_X': RobotCommand.MOVE_REL_X,
            'MOVE_REL_Y': RobotCommand.MOVE_REL_Y,
            'MOVE_REL_Z': RobotCommand.MOVE_REL_Z
        }
        
        command = command_map.get(command_type)
        if command is None:
            return jsonify({'success': False, 'message': '未知命令'})
        
        result = tcp_server.send_command(command, *params)
        return jsonify(result)
    except Exception as e:
        return jsonify({'success': False, 'message': f'发送命令失败: {str(e)}'})


@app.route('/api/laser/power', methods=['POST'])
def set_laser_power():
    """设置激光功率"""
    global server_status
    data = request.get_json()
    power = data.get('power', 3000)
    
    server_status['laser_power'] = power
    
    if tcp_server and server_status['is_running']:
        result = tcp_server.send_command(RobotCommand.SET_POWER, float(power))
        socketio.emit('status_update', server_status)
        return jsonify(result)
    
    return jsonify({'success': False, 'message': '服务器未运行'})


@app.route('/api/laser/toggle', methods=['POST'])
def toggle_laser():
    """切换激光开关"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['laser_on']:
        # 关闭激光 - 不等待响应，直接更新状态
        result = tcp_server.send_command(RobotCommand.LASER_OFF, wait_response=False)
        server_status['laser_on'] = False
        tcp_server._log_message('已发送关闭激光命令')
    else:
        # 开启激光 - 不等待响应，直接更新状态
        result = tcp_server.send_command(RobotCommand.LASER_ON, wait_response=False)
        server_status['laser_on'] = True
        tcp_server._log_message('已发送开启激光命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/laser/on', methods=['POST'])
def laser_on():
    """开启激光"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['laser_on']:
        return jsonify({'success': False, 'message': '激光已在开启状态'})
    
    result = tcp_server.send_command(RobotCommand.LASER_ON, wait_response=False)
    server_status['laser_on'] = True
    tcp_server._log_message('已发送开启激光命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/laser/off', methods=['POST'])
def laser_off():
    """关闭激光"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if not server_status['laser_on']:
        return jsonify({'success': False, 'message': '激光已在关闭状态'})
    
    result = tcp_server.send_command(RobotCommand.LASER_OFF, wait_response=False)
    server_status['laser_on'] = False
    tcp_server._log_message('已发送关闭激光命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/gas/toggle', methods=['POST'])
def toggle_gas():
    """切换保护气开关"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['gas_on']:
        result = tcp_server.send_command(RobotCommand.GAS_OFF, wait_response=False)
        server_status['gas_on'] = False
        tcp_server._log_message('已发送关闭保护气命令')
    else:
        result = tcp_server.send_command(RobotCommand.GAS_ON, wait_response=False)
        server_status['gas_on'] = True
        tcp_server._log_message('已发送开启保护气命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/gas/on', methods=['POST'])
def gas_on():
    """开启保护气"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['gas_on']:
        return jsonify({'success': False, 'message': '保护气已在开启状态'})
    
    result = tcp_server.send_command(RobotCommand.GAS_ON, wait_response=False)
    server_status['gas_on'] = True
    tcp_server._log_message('已发送开启保护气命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/gas/off', methods=['POST'])
def gas_off():
    """关闭保护气"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if not server_status['gas_on']:
        return jsonify({'success': False, 'message': '保护气已在关闭状态'})
    
    result = tcp_server.send_command(RobotCommand.GAS_OFF, wait_response=False)
    server_status['gas_on'] = False
    tcp_server._log_message('已发送关闭保护气命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/powder/toggle', methods=['POST'])
def toggle_powder():
    """切换送粉器开关"""
    global server_status
    data = request.get_json() or {}
    powder_num = data.get('powder_num', 1)
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['powder_on']:
        result = tcp_server.send_command(RobotCommand.POWDER_OFF, wait_response=False)
        server_status['powder_on'] = False
        tcp_server._log_message('已发送关闭送粉器命令')
    else:
        result = tcp_server.send_command(RobotCommand.POWDER_ON, float(powder_num), wait_response=False)
        server_status['powder_on'] = True
        server_status['powder_num'] = powder_num
        tcp_server._log_message(f'已发送开启送粉器命令（编号:{powder_num}）')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/powder/on', methods=['POST'])
def powder_on():
    """开启送粉器"""
    global server_status
    data = request.get_json() or {}
    powder_num = data.get('powder_num', 1)
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if server_status['powder_on']:
        return jsonify({'success': False, 'message': '送粉器已在开启状态'})
    
    result = tcp_server.send_command(RobotCommand.POWDER_ON, float(powder_num), wait_response=False)
    server_status['powder_on'] = True
    server_status['powder_num'] = powder_num
    tcp_server._log_message(f'已发送开启送粉器命令（编号:{powder_num}）')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/powder/off', methods=['POST'])
def powder_off():
    """关闭送粉器"""
    global server_status
    
    if not tcp_server or not server_status['is_running']:
        return jsonify({'success': False, 'message': '服务器未运行'})
    
    if not server_status['powder_on']:
        return jsonify({'success': False, 'message': '送粉器已在关闭状态'})
    
    result = tcp_server.send_command(RobotCommand.POWDER_OFF, wait_response=False)
    server_status['powder_on'] = False
    tcp_server._log_message('已发送关闭送粉器命令')
    
    socketio.emit('status_update', server_status)
    return jsonify(result)


@app.route('/api/trajectory/import', methods=['POST'])
def import_trajectory():
    """导入轨迹文件"""
    if 'file' not in request.files:
        return jsonify({'success': False, 'message': '未选择文件'})
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'success': False, 'message': '文件名无效'})
    
    try:
        content = file.read().decode('utf-8')
        lines = content.strip().split('\n')
        
        # 解析角度数据
        angles_list = []
        for line in lines:
            parts = line.strip().split(',')
            if len(parts) >= 6:
                angle = [float(parts[i]) for i in range(6)]
                angles_list.append(angle)
        
        return jsonify({
            'success': True,
            'message': f'成功导入 {len(angles_list)} 个轨迹点',
            'data': angles_list
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'解析文件失败: {str(e)}'})


@app.route('/api/program/generate', methods=['POST'])
def generate_program():
    """生成ABB程序"""
    data = request.get_json()
    points = data.get('points', [])
    
    try:
        program_lines = ['MODULE Module1', '']
        
        # 生成robtarget定义
        for i, point in enumerate(points, 1):
            if len(point) >= 7:
                x, y, z = point[0], point[1], point[2]
                q1, q2, q3, q4 = point[3], point[4], point[5], point[6]
                robtarget = f'\tCONST robtarget cam{i} := [[{x},{y},{z}],[{q1},{q2},{q3},{q4}],[-1,0,0,0],[9E+09,9E+09,9E+09,9E+09,9E+09,9E+09]];'
                program_lines.append(robtarget)
        
        program_lines.append('')
        program_lines.append('\tPROC main()')
        
        # 生成MoveL指令
        for i in range(1, len(points) + 1):
            program_lines.append(f'\t\tMoveL cam{i}, v10, fine, tool1\\WObj:=wobjdadi;')
            program_lines.append(f'\t\tWaitTime 1;')
        
        program_lines.append('\tENDPROC')
        program_lines.append('ENDMODULE')
        
        program = '\n'.join(program_lines)
        
        return jsonify({
            'success': True,
            'program': program
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'生成程序失败: {str(e)}'})


# ==================== WebSocket事件 ====================

@socketio.on('connect')
def handle_connect():
    """客户端连接"""
    emit('server_status', server_status)


@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开"""
    pass


if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5002, debug=True)
