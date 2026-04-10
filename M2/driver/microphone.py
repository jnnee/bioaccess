import serial
import time
import threading
import json
import os
import sounddevice as sd
import numpy as np
import time
# ============================================= 串口协议解析 =========================================
class SerialCommunicationProtocol:
    def __init__(self):
        self.sync_header = 0xA5
        self.user_id = 0x01

        self.count = 0
        self.frame_len = 0
        self.frame_data = []

    def calculate_checksum(self, message_bytes):
        # 计算除校验码外的所有字节的和
        checksum = sum(message_bytes) & 0xFF
        # 取反并加1得到校验码
        return (~checksum + 1) & 0xFF
    
    def judge_frame_recv_ok(self, data):
        # 找到帧头
        if self.count == 0 and data == self.sync_header :
            self.count = 1
            self.frame_data.clear()
            self.frame_data.append(data)
            return None
        elif self.count == 1 :
            if data == self.user_id : # 找到用户ID
                self.count = 2
                self.frame_data.append(data)
            else : # 未找到用户ID，丢弃帧数据
                self.frame_data.clear()
                self.count = 0
            return None
        
        if self.count > 1 :
            self.count += 1
            self.frame_data.append(data)
        
        if self.count == 5 : # 此时应该已接收到消息长度
            self.frame_len = int.from_bytes(self.frame_data[3:5], byteorder='little')
            return None
        
        if self.count == (self.frame_len+8) : # 此时帧数据应该已接收完成
            self.count = 0
            return self.frame_data
        
        return None

    def parse_message(self, message_bytes):
        if len(message_bytes) < 7:
            return None
        
        sync_header = message_bytes[0]
        user_id = message_bytes[1]
        message_type = message_bytes[2]
        message_length = int.from_bytes(message_bytes[3:5], byteorder='little')
        message_id = int.from_bytes(message_bytes[5:7], byteorder='little')
        message_data = message_bytes[7:-1]
        checksum = message_bytes[-1]

        # Validate the message
        if sync_header != self.sync_header or user_id != self.user_id:
            return None

        calculated_checksum = self.calculate_checksum(message_bytes[:-1])
        if calculated_checksum != checksum:
            return None

        if isinstance(message_data, list):
            message_data = bytes(message_data)  # 将列表转换为字节序列

        # 尝试将message_data解码为UTF-8字符串
        try:
            message_data_str = message_data.decode('utf-8')
        except UnicodeDecodeError:
            # 如果解码失败，则保持原始字节数据
            message_data_str = message_data

        return {
            'sync_header': sync_header,
            'user_id': user_id,
            'message_type': message_type,
            'message_length': message_length,
            'message_id': message_id,
            'message_data': message_data_str,
            'checksum': checksum
        }

    def generate_message(self, message_type, message_id, message_data):
        message_length = len(message_data)
        length_bytes = message_length.to_bytes(2, byteorder='little')
        message_id = message_id % 65535

        message_bytes = bytearray([
            self.sync_header,
            self.user_id,
            message_type,
            length_bytes[0],
            length_bytes[1],
            (message_id >> 8) & 0xFF,
            message_id & 0xFF
        ])
        message_bytes.extend(message_data)

        checksum = self.calculate_checksum(message_bytes)
        message_bytes.append(checksum)

        return bytes(message_bytes)
    
    def get_type_from_message(self, message_str):
        try:
            # 将输入的字符串解析为Python字典
            message = json.loads(message_str['message_data'])
            if not message:
                return None
            type_value = message.get('type')
            return type_value
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"处理过程中发生错误: {e}")
            return None
    
    def get_version_from_message(self, message_str):
        try:
            # 将输入的字符串解析为Python字典
            message = json.loads(message_str['message_data'])
            if not message:
                return None
            version = message.get('content')
            return version
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"处理过程中发生错误: {e}")
            return None

    def get_code_from_message(self, message_str):
        try:
            # 将输入的字符串解析为Python字典
            message = json.loads(message_str['message_data'])
            if not message:
                return None
            code = message.get('code')
            return code
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"处理过程中发生错误: {e}")
            return None
    
    def get_keyword_from_message(self, message_str):
        try:
            # 将输入的字符串解析为Python字典
            message = json.loads(message_str['message_data'])
            # 获取info字段的内容，并再次解析为字典
            keyword = message.get('content', {}).get('keyword', '')
            if not keyword:
                return None
            
            return keyword
        
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"处理过程中发生错误: {e}")
            return None

    def get_angle_from_message(self, message_str):
        try:
            # 将输入的字符串解析为Python字典
            message = json.loads(message_str['message_data'])
            # 获取info字段的内容，并再次解析为字典
            info_str = message.get('content', {}).get('info', '')
            if not info_str:
                return None
            
            info = json.loads(info_str)
            
            # 从info字典中获取angle值
            angle = info.get('ivw', {}).get('angle')
            
            return angle
        
        except json.JSONDecodeError as e:
            print(f"JSON解析错误: {e}")
            return None
        except Exception as e:
            print(f"处理过程中发生错误: {e}")
            return None

# ============================================= 麦克风阵列 =========================================
class MicrophoneController:
    def __init__(self, uartname="/dev/wheeltec_mic", rec_dev_name="hw:CARD=XFMDPV0018,DEV=0"):
        self.rec_dev_name = rec_dev_name
        # 串口
        self.uartname = uartname
        self.ser = None
        self.thread = None
        self.running = False
        self.protocol = SerialCommunicationProtocol()
        self.code = 255
        self.handshake = False
        self.msgid = 1000
        # 唤醒
        self.if_awake = 0
        self.angle_int = 0
        self.awake_callback = None
        self.wakeup_keywords = ""
        # 版本信息
        self.version = None
        # 录音
        self.recording = False
        self.stream = None
        self.record_callback = None
        
    def open(self):
        if self.running == True :
            return True
        try:
            self.handshake = False
            self.ser = serial.Serial(self.uartname, baudrate=115200, timeout=3)
            self.running = True
            self.thread = threading.Thread(target=self.serial_listen)
            self.thread.daemon = True 
            self.thread.start()
            return True
        except serial.SerialException as e:
            print(f"Can't Open Serial Port: {e}")
            return False
    
    def close(self):
        if not self.running:
            return 
        self.running = False
        self.thread.join()
        self.ser.close()
    
    def get_link_sta(self):
        return self.handshake
    
    def set_awake_callback(self,callback=None):
        self.awake_callback = callback
    
    # 设置唤醒词,内容为拼音+声调，例如：设置唤醒词“你好小陆”，输入work的为"ni2 hao3 xiao3 lu4"
    def set_awake_word(self, word):
        message = {
            "type": "wakeup_keywords",
            "content": {
                "keyword": word,  # 唤醒词
                "threshold": "600",  # 阈值
            }
        }
        self.handshake = False
        self.msgid += 1
        sendByte = self.protocol.generate_message(0x05, self.msgid, json.dumps(message).encode('utf-8'))
        self.ser.write(sendByte)
        self.wait_for_handshake(30)
        return True

    # 获取版本信息
    def get_version(self):
        message = {
            "type": "version"
        }
        self.code = 255
        self.msgid += 1
        sendByte = self.protocol.generate_message(0x05, self.msgid, json.dumps(message).encode('utf-8'))
        self.ser.write(sendByte)
        if self.wait_for_status() :
            return self.version
        return None
    
    # 设置主麦ID(手动唤醒)
    def set_major_mic(self, num):
        if num < 0 or num > 5 :
            print("num must in 0~5")
            return False
        message = {
            "type": "manual_wakeup",
            "content": {
                "beam": num
            }
        }
        self.code = 255
        self.msgid += 1
        sendByte = self.protocol.generate_message(0x05, self.msgid, json.dumps(message).encode('utf-8'))
        self.ser.write(sendByte)
        if self.wait_for_status() :
            self.if_awake = 1
            return True
        return False
    
    def start_recording(self, cb=None):
        """开始录音。"""
        if not self.recording:
            self.record_callback = cb
            self.recording = True
            self.audio_data = []  # 清空之前的数据
            self.stream = sd.InputStream(callback=self._audio_callback, channels=1, 
                                         samplerate=16000, dtype='int16')
            self.stream.start()

    def stop_recording(self):
        """停止录音并返回录音数据。"""
        if self.recording:
            self.recording = False
            self.stream.stop()

            # 关闭流
            self.stream.close()
        else:
            print("当前没有正在进行的录音。")

    def wait_for_status(self, timeout=3):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.code == 0 :
                return True
            time.sleep(0.1)  # 每隔100毫秒检查一次状态
        return False

    def wait_for_handshake(self, timeout=5):
        start_time = time.time()
        while time.time() - start_time < timeout:
            if self.handshake == True :
                return True
            time.sleep(0.1)  # 每隔100毫秒检查一次状态
        return False

    def serial_listen(self):
        while self.running:
            if self.ser.in_waiting > 0:
                buffer = self.ser.read(self.ser.in_waiting)
                for one in buffer:
                    self.serial_recv_deal(one)
                    
            else:
                time.sleep(0.1)
              
    def serial_recv_deal(self, data):
        res = self.protocol.judge_frame_recv_ok(data)
        if res == None :
            return
        packet = self.protocol.parse_message(res)
        if packet == None :
            return 

        if packet['message_type'] == 0x01 :
            self.handshake = True
            sendByte = self.protocol.generate_message(0xff, packet['message_id'], bytearray([0xA5, 0x00, 0x00, 0x00]))
            self.ser.write(sendByte)
        if packet['message_type'] == 0x04 :
            typestr = self.protocol.get_type_from_message(packet)
            if typestr == "version" : # 版本信息
                self.version = self.protocol.get_version_from_message(packet)
            
            if typestr == "aiui_event" : # 唤醒
                self.if_awake = 1
                self.angle_int = self.protocol.get_angle_from_message(packet)
                if self.awake_callback != None :
                    self.awake_callback()
                print("麦克风唤醒，角度:", self.angle_int)
            
            if typestr == "wakeup_keywords" : # 修改唤醒词
                pass
            if typestr == "manual_wakeup" : # 手动唤醒
                pass

            self.code = self.protocol.get_code_from_message(packet)
    
    def _audio_callback(self, indata, frames, time, status):
        """回调函数，在每次有新的音频数据可用时被调用。"""
        if status:
            print(status)
        if self.recording:
            if self.record_callback != None :
                self.record_callback(indata.copy())

        

# ============================================= 示例 =========================================
audio_data = []

def Direction():
    print("demo示例为输入命令, 调用对应的函数, 可以简单熟悉麦克风相关的基本功能, 如:")
    print("0命令, 退出")
    print("1命令, 获取麦克分阵列版本号")
    print("2命令, 设置自定义唤醒词，设置后掉电不丢失")
    print("3命令, 设置主麦id")
    print("4命令, 开启降噪音频录音功能, 执行该命令前请务必保持设备为唤醒状态")
    print("5命令, 停止降噪音频录音功能,在指定的路径中保存音频文件")

def audio_callback(pcm_data):
    global audio_data
    # print("\r", end='', flush=True)
    # print("data len:", len(pcm_data), end='', flush=True)
    audio_data.append(pcm_data)

def awake_callback():
    print("this is awake_callback")

def main():
    global audio_data

    mic = MicrophoneController()
    # 打开麦克风
    print(">>>>>麦克风启动中，请等待")
    ret = mic.open()
    if ret == False :
        print(">>>>>麦克风打开失败")
        return 
    else :
        print(">>>>>麦克风打开成功")

    # 设置唤醒回调
    mic.set_awake_callback(awake_callback)

    Direction()
    while True:
        print("\n>>>>>请输入指令:")
        try:
            a = input().strip()
            cmd = int(a)
        except Exception as e:
            print(">>>>>指令有误, 请重新输入")
            time.sleep(1)
            continue
        if cmd == 0:
            break
        elif cmd == 1: # 获取版本信息
            print(mic.get_version())
        elif cmd == 2: # 设置唤醒词
            word = input(">>>>>请输入唤醒词,拼音+声调，例如：唤醒词“你好小陆”，输入“ni2 hao3 xiao3 lu4”:")
            if len(word) >= 12 :
                print("word:",word)
                print(">>>>>设置唤醒词设置中，请稍等")
                ret = mic.set_awake_word(word)
                if ret :
                    print(">>>>>设置唤醒词成功")
                    continue
            print(">>>>>设置唤醒词失败")
        elif cmd == 3:
            mic_id = 0
            print(">>>>>请输入主麦克风id:")
            while True:
                try:
                    micstr = input().strip()
                    if int(micstr) > 5 or int(micstr) < 0:
                        print(">>>>>请重新输入主麦克风id:")
                    else:
                        break
                except Exception as e:
                    print(">>>>>请重新输入主麦克风id:")
                    time.sleep(0.1)
            mic_id = int(micstr)
            ret = mic.set_major_mic(mic_id)
            if ret :
                print(">>>>>设置主麦ID成功")
            else :
                print(">>>>>设置主麦ID失败")
        elif cmd == 4:
            if mic.if_awake == False :
                print(">>>>>您还未唤醒或设置主麦方向, 请唤醒或设置后再进行录音操作")
                continue
            print("开始录音...")
            mic.start_recording(audio_callback)
        elif cmd == 5:
            print("停止录音")
            mic.stop_recording()
            audio_data_np = np.concatenate(audio_data, axis=0)
            print(f"录音长度: {len(audio_data_np)} samples")
            print("播放降噪音频命令:aplay audio_16000_1_S16_LE.pcm -r 16000 -f S16_LE -c 1 -D plughw:Device")
            with open("audio_16000_1_S16_LE.pcm", 'wb') as pcm_file:
                pcm_file.write(audio_data_np.tobytes())
    mic.close()

def getAudio(audioTime = 4, save_path="audio_test"):
    global audio_data
    audio_data = []  # 重置音频数据缓存

    mic = MicrophoneController()
    
    print(">>>>>麦克风启动中，请等待")
    if not mic.open():
        print(">>>>>麦克风打开失败")
        return False

    print(">>>>>麦克风打开成功")
    mic.set_awake_callback(awake_callback)

    # 麦克风设置
    mic_id = 3
    if not mic.set_major_mic(mic_id):
        print(">>>>>设置主麦ID失败")
        mic.close()
        return False

    print(">>>>>设置主麦ID成功")
    if not mic.if_awake:
        print(">>>>>麦克风未唤醒")
        mic.close()
        return False

    # 开始录音
    print(f">>>>>开始录音，时长 {audioTime} 秒...")
    mic.start_recording(audio_callback)
    
    # 设置录音时长
    time.sleep(audioTime)
    
    # 停止录音
    mic.stop_recording()
    print(">>>>>停止录音")

    # 保存音频文件
    audio_data_np = np.concatenate(audio_data, axis=0)
    print(f">>>>>录音长度: {len(audio_data_np)} samples")
    
    # 确保保存目录存在
    # os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'wb') as pcm_file:
        pcm_file.write(audio_data_np.tobytes())
    
    print(f">>>>>音频文件已保存至：{os.path.abspath(save_path)}")

    mic.close()


if __name__ == "__main__":
    main()
