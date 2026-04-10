'''通用工具函数'''
import tkinter as tk
from tkinter import scrolledtext
import time
import os
import sys 
_current_dir = os.path.dirname(os.path.abspath(__file__)) # UI directory
_project_root = os.path.dirname(_current_dir) #
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)
# 尝试导入 QuerySerial，如果失败则定义一个虚拟类以避免在没有硬件的环境中出错
try:
    from light import QuerySerial # 假设 light.py 和 QuerySerial 类存在
except ImportError:
    print("警告: 'light.QuerySerial' 未找到。灯光控制功能将不可用。")
    class QuerySerial:
        def __init__(self, port):
            print(f"虚拟 QuerySerial 初始化于端口 {port}")
        def turn_on_green(self):
            print("虚拟 QuerySerial: 打开绿灯")
        def turn_off_green(self):
            print("虚拟 QuerySerial: 关闭绿灯")
        def turn_on_yellow(self):
            print("虚拟 QuerySerial: 打开黄灯")
        def turn_off_yellow(self):
            print("虚拟 QuerySerial: 关闭黄灯")
        def close_serial(self):
            print("虚拟 QuerySerial: 关闭串口")

from UI.config import SERIAL_PORT_LIGHT # 从config.py导入串口配置

def crop_img(img, box):
    '''根据传入的boundingBox裁剪图像'''
    box = [int(coord) for coord in box]
    cropped_frame = img.crop(box)  # 裁剪图像
    return cropped_frame

def box_top_center(box):
    x1, y1, x2, y2 = box
    return (x1 + x2) / 2, y1

class TextRedirector(object):
    def __init__(self, widget, tag="stdout"):
        self.widget = widget
        self.tag = tag

    def write(self, str_val):
        self.widget.configure(state='normal')
        self.widget.insert(tk.END, str_val, (self.tag,))
        self.widget.see(tk.END)
        self.widget.configure(state='disabled')

def lighting(color):
    serial_port = SERIAL_PORT_LIGHT # 使用配置文件中的串口
    # 检查串口是否真实存在或是否为虚拟设备路径
    if os.path.exists(serial_port) or serial_port.startswith('/dev/ttyUSB'): # 简单检查路径是否存在，对于Linux设备文件
        try:
            qs = QuerySerial(serial_port)
        except Exception as e:
            print(f"无法连接到串口 {serial_port}: {e}. 灯光控制不可用。")
            return # 如果无法连接串口，则不执行后续操作
    else:
        print(f"串口 {serial_port} 未找到。灯光控制不可用。")
        return

    if color == "red":
        print("亮红灯")
        # 亮红灯
        i = 0
        while i < 4:
            qs.turn_on_green() # 注意：原始代码中红灯控制调用的是 turn_on_green/turn_off_green
            time.sleep(0.5)
            qs.turn_off_green()
            time.sleep(0.5)
            i += 1
        qs.close_serial()
    elif color == "green":
        # 亮绿灯
        print("亮绿灯")
        i = 0
        while i < 4:
            qs.turn_on_yellow() # 注意：原始代码中绿灯控制调用的是 turn_on_yellow/turn_off_yellow
            time.sleep(0.5)
            qs.turn_off_yellow()
            time.sleep(0.5)
            i += 1
        qs.close_serial()
    else:
        print(f"未知的灯光颜色: {color}")

# 用于从 txt 文件加载和保存用户特征向量的新函数

def load_user_embeddings(file_path: str) -> dict:
    """
    从指定文件加载用户特征向量。
    文件格式为每行: username: [json_array_of_embedding_values]
    """
    import json
    import os
    embeddings = {}
    if not os.path.exists(file_path):
        # 如果文件不存在，可以选择创建一个空文件或只是返回空字典
        # 为了与保存逻辑一致，如果文件不存在，读取时返回空字典，保存时会创建文件
        return embeddings
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    # 使用 partition 更稳健地处理分隔符
                    username, separator, embedding_json = line.partition(': ')
                    if not separator: # 如果找不到': '分隔符
                        print(f"警告: 格式不正确的行 (缺少 ': '): {line}")
                        continue
                    
                    embedding_list = json.loads(embedding_json)
                    if isinstance(embedding_list, list):
                        embeddings[username] = embedding_list
                    else:
                        print(f"警告: 用户 '{username}' 的特征向量格式无效 (不是列表): {embedding_json}")
                except json.JSONDecodeError:
                    print(f"警告: 无法解码用户 '{username}' 的JSON特征向量: {embedding_json}")
                except Exception as e_line: # 捕获该行解析的其他潜在错误
                    print(f"警告: 解析行时出错 '{line}': {e_line}")
    except Exception as e_file:
        print(f"读取特征文件 '{file_path}' 时发生错误: {e_file}")
    return embeddings

def save_user_embeddings(file_path: str, embeddings_dict: dict):
    """
    将用户特征向量字典保存到指定文件。
    文件格式为每行: username: [json_array_of_embedding_values]
    旧内容将被覆盖。
    """
    import json
    import numpy as np # 需要处理numpy数组
    import os

    try:
        # 确保目录存在
        dir_name = os.path.dirname(file_path)
        if dir_name and not os.path.exists(dir_name):
            os.makedirs(dir_name)
            print(f"创建目录: {dir_name}")

        with open(file_path, 'w', encoding='utf-8') as f:
            for username, embedding_data in embeddings_dict.items():
                embedding_list = []
                if isinstance(embedding_data, np.ndarray):
                    embedding_list = embedding_data.tolist()
                elif isinstance(embedding_data, list):
                    # 进一步确保列表内元素是基本类型 (float, int)
                    embedding_list = [float(item) if isinstance(item, (np.float32, np.float64, float, int)) else item for item in embedding_data]
                    # 检查是否有非数字类型未被转换
                    if any(not isinstance(item, (float, int)) for item in embedding_list):
                        print(f"警告: 用户 '{username}' 的特征向量列表包含非数字项，可能导致JSON序列化问题。列表: {embedding_list[:5]}...") # 打印前5项以供调试
                        # 根据策略，可以选择跳过这个用户，或者尝试强制转换，或者让json.dumps处理
                        # 这里我们让json.dumps尝试处理，它可能会报错
                else:
                    print(f"警告: 用户 '{username}' 的特征向量类型不受支持: {type(embedding_data)}。跳过保存。")
                    continue
                
                try:
                    # 对于行式存储，通常不需要缩进，以便于解析，但为了可读性，可以加上
                    embedding_json = json.dumps(embedding_list) # 用户请求的格式是紧凑的列表
                    line = f"{username}: {embedding_json}\n"
                    f.write(line)
                    #f.write(f"{username}: {embedding_json}")
                except TypeError as e_json:
                    print(f"警告: 无法将用户 '{username}' 的特征向量序列化为JSON: {e_json}。数据 (前5项): {embedding_list[:5]}...")
    except Exception as e:
        print(f"写入特征文件 '{file_path}' 时发生错误: {e}")