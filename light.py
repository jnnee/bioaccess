import serial
import time
class QuerySerial(object):
    """
    获取信号灯相应传感器的值
    """

    def __init__(self, port):
        self.port = port
        self.ser = serial.Serial(self.port, 9600, timeout=0.2)
        self.ser.flushInput()
        self.ser.flushOutput()

    def exec_cmd(self, command):
        """
        执行led控制
        :param command: 16进制值
        :return:
        """
        try:
            cmd = bytes.fromhex(command)
            self.ser.reset_input_buffer()
            self.ser.reset_output_buffer()
            self.ser.write(cmd)
        except Exception as e:
            logger.error('4150_data error: ' + str(e))

    def turn_on_red(self):
        """
        开启红灯 三路
        :return:
        """
        # print('打开黄灯')
        command = 'FE 05 00 02 FF 00 39 F5'
        self.exec_cmd(command)

    def turn_off_red(self):
        """
        关闭红灯
        :return:
        """
        # print('关闭黄灯')
        command = 'FE 05 00 02 00 00 78 05'
        self.exec_cmd(command)

    def turn_on_yellow(self):
        """
        开启黄灯 二路
        :return:
        """
        # print('打开绿灯')
        command = 'FE 05 00 01 FF 00 C9 F5'
        self.exec_cmd(command)

    def turn_off_yellow(self):
        """
        关闭黄灯
        :return:
        """
        # print('关闭绿灯')
        command = 'FE 05 00 01 00 00 88 05'
        self.exec_cmd(command)

    def turn_on_green(self):
        """
        打开绿灯 一路
        :return:
        """
        # print('打开红灯')
        command = 'FE 05 00 00 FF 00 98 35'
        self.exec_cmd(command)

    def turn_off_green(self):
        """
        关闭绿灯
        :return:
        """
        # print('关闭红灯')
        command = 'FE 05 00 00 00 00 D9 C5'
        self.exec_cmd(command)


    def close_serial(self):
        """
        关闭串口
        :return:
        """
        try:
            self.ser.flushInput()
            self.ser.flushOutput()
            self.ser.close()
        except Exception as e:
            print(e)
if __name__ == '__main__':
    serial_port = '/dev/ttyUSB0'
    qs = QuerySerial(serial_port)
    qs.turn_on_green()
    # 延时
    time.sleep(0.5)
    # 关闭红灯
    qs.turn_off_green()
    # 延时
    time.sleep(0.5)
    qs.turn_on_red()
    # 延时
    time.sleep(0.5)
    qs.turn_off_red()
    time.sleep(0.5)
    # 延时
    qs.turn_on_yellow()
    # 延时
    time.sleep(0.5)
    qs.turn_off_yellow()
    qs.close_serial()