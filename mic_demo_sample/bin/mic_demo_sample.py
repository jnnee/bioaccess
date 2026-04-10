import time
import ctypes
from ctypes import CFUNCTYPE, c_char_p, c_int, c_uint8, POINTER, Structure, c_void_p, c_uint
import atexit

# 定义业务消息结构体
class business_msg_t(Structure):
    _fields_ = [
        ("handle", c_uint),           # unsigned char
        ("version", c_uint8),          # unsigned char
        ("opcode", c_uint8),           # unsigned char
        ("modId", c_uint8),            # unsigned char
        ("msgId", c_uint8),            # unsigned char
        ("data", POINTER(c_uint8)),    # unsigned char *data
        ("length", c_int)              # int
    ]

major_mic_id = 5  # 初始化主麦ID
DENOISE_SOUND_PATH = b"./mic_demo_sample/audio/mic_demo_vvui_deno_py_oneSD.pcm"  # 模拟路径
ORIGINAL_SOUND_PATH = b"./mic_demo_sample/audio/mic_demo_vvui_ori_py_110.pcm"  # 模拟路径
SYSTEM_CONFIG_PATH=b"./mic_demo_sample/tmp/config.txt"
SYSTEM_PATH=b"./mic_demo_sample/tmp/system.tar"

# 添加共享库
lib = ctypes.CDLL('/usr/lib/libhid_lib.so')  

# 获取lib的全局变量
is_boot = ctypes.c_int.in_dll(lib, 'is_boot')

# 定义hid_open函数的参数类型和返回类型
lib.hid_open.argtypes = []
lib.hid_open.restype = ctypes.c_void_p

# 定义回调函数类型
pfunc_send_msg = CFUNCTYPE(c_int, POINTER(c_uint8), c_int)
pfunc_recv_msg = CFUNCTYPE(c_int, POINTER(c_uint8), c_int)
pfunc_business_proc_callback = CFUNCTYPE(c_int, business_msg_t)
pfunc_err_proc = CFUNCTYPE(None, c_char_p)

# 定义函数原型
# get_software_version
lib.get_software_version.restype = ctypes.c_char_p
# whether_upgrade_succeed
lib.whether_upgrade_succeed.argtypes = [ctypes.POINTER(ctypes.c_ubyte)]
lib.whether_upgrade_succeed.restype = None
# send_resource
lib.send_resource.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.c_char_p, ctypes.c_int]
lib.send_resource.restype = None
# send_resource_info
lib.send_resource_info.argtypes = [ctypes.c_char_p, ctypes.c_int]
lib.send_resource_info.restype = None

# get_original_sound
lib.get_original_sound.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_ubyte)]
lib.get_original_sound.restype = ctypes.c_int
# get_denoised_sound
lib.get_denoised_sound.argtypes = [ctypes.c_char_p, ctypes.POINTER(ctypes.c_ubyte)]
lib.get_denoised_sound.restype = ctypes.c_int


# whether_set_succeed
lib.whether_set_succeed.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]
lib.whether_set_succeed.restype = ctypes.c_int
# whether_set_resource_info
lib.whether_set_resource_info.argtypes = [ctypes.POINTER(ctypes.c_ubyte)]
lib.whether_set_resource_info.restype = None
# set_awake_word
lib.set_awake_word.argtypes = [ctypes.c_char_p]
lib.set_awake_word.restype = ctypes.c_int

# get_protocol_version
lib.get_protocol_version.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_char)]
lib.get_protocol_version.restype = ctypes.c_int

# get_awake_mic_id
lib.get_awake_mic_id.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]
lib.get_awake_mic_id.restype = ctypes.c_int

# get_awake_mic_angle
lib.get_awake_mic_angle.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]
lib.get_awake_mic_angle.restype = ctypes.c_int

# get_led_based_angle
lib.get_led_based_angle.argtypes = [ctypes.c_int]
lib.get_led_based_angle.restype = ctypes.c_int

# set_major_mic_id
lib.set_major_mic_id.argtypes = [ctypes.c_int]
lib.set_major_mic_id.restype = ctypes.c_int

# set_target_led_on
lib.set_target_led_on.argtypes = [ctypes.c_int]
lib.set_target_led_on.restype = ctypes.c_int

# set_target_led_on
lib.whether_set_awake_word.argtypes = [ctypes.POINTER(ctypes.c_ubyte), ctypes.POINTER(ctypes.c_ubyte)]
lib.whether_set_awake_word.restype = ctypes.c_int

# ========================================================================================== #
def businessMsg_mod1(businessMsg):

    global major_mic_id

    if businessMsg.msgId == 0x01:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>您已开启录音\n")

    elif businessMsg.msgId == 0x02:
        file_name = DENOISE_SOUND_PATH
        lib.get_denoised_sound(file_name, businessMsg.data)

    elif businessMsg.msgId == 0x03:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>您已停止录音\n")

    elif businessMsg.msgId == 0x04:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>开/关原始音频成功\n")

    elif businessMsg.msgId == 0x05:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>设置主麦克风和灯光成功,升级版本不推荐使用\n")

    elif businessMsg.msgId == 0x06:
        file_name_ori = ORIGINAL_SOUND_PATH
        lib.get_original_sound(file_name_ori, businessMsg.data)

    elif businessMsg.msgId == 0x07:
        key2 = (ctypes.c_ubyte * 5)(*[ord(c) for c in "beam"])
        major_id = lib.whether_set_succeed(businessMsg.data, key2)
        major_mic_id = major_id
        print(f"\n>>>>>主麦克风id为{major_mic_id}\n")

    elif businessMsg.msgId == 0x08:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>设置主麦克风成功\n")

    elif businessMsg.msgId == 0x09:
        key = (ctypes.c_ubyte * 8)(*[ord(c) for c in "errcode"])
        status = lib.whether_set_succeed(businessMsg.data, key)
        if status == 0:
            print("\n>>>>>设置灯光成功\n")

def businessMsg_mod2(businessMsg):

    global major_mic_id

    if businessMsg.msgId == 0x01:
        key1 = b"beam"
        key2 = b"angle"
        # 分配内存给 key1 和 key2
        key1_c = (ctypes.c_ubyte * len(key1)).from_buffer_copy(key1)
        key2_c = (ctypes.c_ubyte * len(key2)).from_buffer_copy(key2)

        major_mic_id = lib.get_awake_mic_id(businessMsg.data, key1_c)
        mic_angle = lib.get_awake_mic_angle(businessMsg.data, key2_c)

        if 0 <= major_mic_id <= 5 and 0 <= mic_angle <= 360:
            if_awake = 1
            led_id = lib.get_led_based_angle(mic_angle)
            ret1 = lib.set_major_mic_id(major_mic_id)
            ret2 = lib.set_target_led_on(led_id)
            if ret1 == 0 and ret2 == 0:
                print(f"\n>>>>>第{major_mic_id}个麦克风被唤醒")
                print(f"\n>>>>>唤醒角度为:{mic_angle}")
                print(f"\n>>>>>已点亮{led_id}灯")

    elif businessMsg.msgId == 0x08:
        key1 = b"errstring"
        # 分配内存给 key1
        key1_c = (ctypes.c_ubyte * len(key1)).from_buffer_copy(key1)
        result = lib.whether_set_awake_word(businessMsg.data, key1_c)
        if result == 0:
            print("\n>>>>>唤醒词设置成功")
        elif result == -2:
            print("\n>>>>>唤醒词设置失败")

def businessMsg_mod3(businessMsg):
    global is_boot
    if businessMsg.msgId != 0x01 :
        return 
    # 定义key
    key = (ctypes.c_ubyte * 7)(*[ord(c) for c in "status"])
    # 调用whether_set_succeed函数
    status = lib.whether_set_succeed(businessMsg.data, key)
    # 定义protocol_version
    protocol_version = (ctypes.c_char * 40)()
    # 调用get_protocol_version函数
    ret = lib.get_protocol_version(businessMsg.data, protocol_version)
    # 获取软件版本
    software_version = lib.get_software_version().decode('utf-8')
    # 获取软件版本
    print(f">>>>>麦克风{(status == 0 and '正常工作' or '正在启动')},软件版本为:{software_version},协议版本为:{protocol_version.value.decode('utf-8')}")
    if status == 1 :
        file_name = SYSTEM_CONFIG_PATH
        lib.send_resource_info(file_name, 0)
    else :
        is_boot.value = 1
        print("麦克风已启动")

def businessMsg_mod4(businessMsg):
    if businessMsg.msgId == 0x01:
        lib.whether_set_resource_info(businessMsg.data)
    elif businessMsg.msgId == 0x03:  # 文件接收结果
        lib.whether_set_resource_info(businessMsg.data)
    elif businessMsg.msgId == 0x04:  # 查看设备升级结果
        lib.whether_upgrade_succeed(businessMsg.data)
    elif businessMsg.msgId == 0x05:  # 下发文件
        file_name = SYSTEM_PATH
        lib.send_resource(businessMsg.data, file_name, 1)
    elif businessMsg.msgId == 0x08:  # 获取升级配置文件
        try:
            print(f"config.json: {ctypes.string_at(businessMsg.data).decode('utf-8')}")
        except Exception as e:
            print(f"businessMsg.msgId == 0x08")
        

# 定义Python回调函数
def business_proc_callback_impl(businessMsg):
    # print(f"ModId:{businessMsg.modId} MsgId:{businessMsg.msgId}")
    if businessMsg.modId == 0x01 :
        businessMsg_mod1(businessMsg)
    elif businessMsg.modId == 0x02 :
        businessMsg_mod2(businessMsg)
    elif businessMsg.modId == 0x03 :
        businessMsg_mod3(businessMsg)
    elif businessMsg.modId == 0x04 :
        businessMsg_mod4(businessMsg)

    return 0  # 成功

def err_proc_impl(err):
    print(f"Error: {err.decode('utf-8')}")


# 将Python回调函数转换为C回调函数
business_proc_callback = pfunc_business_proc_callback(business_proc_callback_impl)
err_proc = pfunc_err_proc(err_proc_impl)

# 获取C库中的send_to_usb_device和recv_from_usb_device函数
send_to_usb_device_c = lib.send_to_usb_device
recv_from_usb_device_c = lib.recv_from_usb_device

# 设置C库函数的参数类型和返回类型
send_to_usb_device_c.argtypes = [POINTER(c_uint8), c_int]
send_to_usb_device_c.restype = c_int
recv_from_usb_device_c.argtypes = [POINTER(c_uint8), c_int]
recv_from_usb_device_c.restype = c_int

# 将C库中的函数转换为CFUNCTYPE实例
send_to_usb_device_c = pfunc_send_msg(send_to_usb_device_c)
recv_from_usb_device_c = pfunc_recv_msg(recv_from_usb_device_c)

# 定义protocol_proc_init函数的参数类型和返回类型
lib.protocol_proc_init.argtypes = [pfunc_send_msg, pfunc_recv_msg, pfunc_business_proc_callback, pfunc_err_proc]
lib.protocol_proc_init.restype = c_int

# ============================================================================================== #
# 读取唤醒词
def read_awake_word():
    while True:
        word = input("\n>>>>>请输入唤醒词,4-6个汉字:\n")
        if 12 <= len(word.encode('utf-8')) <= 18:
            break
        else:
            print("\n>>>>>唤醒词不符合要求,请重新输入\n")
    return word

def isnumber(s, mode):
    try:
        if mode == 1:
            int(s)
        elif mode == 2:
            int(s)
        return 0
    except ValueError:
        return 1

def Direction():
    print("demo示例为输入命令，调用对应的函数，可以简单熟悉麦克风相关的基本功能，如:")
    print("1命令，获取麦克风的工作状态，若麦克风未启动，则麦克风会自动启动至工作状态")
    print("2命令，开启降噪音频录音功能，执行该命令前请务必保持设备为唤醒状态")
    print("3命令，停止降噪音频录音功能,在指定的路径中保存音频文件")
    print("4命令，开启原始音频录音功能，执行该命令前请务必保持设备为唤醒状态")
    print("5命令，停止原始音频录音功能,在指定的路径保存音频文件")
    print("6命令，同时开启降噪音频和原始音频录音功能，执行该命令前请务必保持设备为唤醒状态")
    print("7命令，同时停止降噪音频和原始音频录音功能，在指定的路径保存音频文件")
    print("8命令，设置主麦id")
    print("9命令, 获取主麦克风id")
    print("10命令,点亮和关闭灯光")
    print("11命令,设置自定义唤醒词")


def main():
    global major_mic_id

    # 打开麦克风设备
    lib.hid_close()
    handle = lib.hid_open()
    if not handle:
        print("无法打开麦克风设备，请检查设备连接")
        return
    
    status = lib.protocol_proc_init(send_to_usb_device_c, recv_from_usb_device_c, business_proc_callback, err_proc)
    if status == 0:
        print("初始化成功")
    else:
        print("初始化失败")
        return 

    Direction()
    
    lib.get_system_status()
    
    while True:
        print("\n>>>>>请输入指令:")
        a = input().strip()
        ret = isnumber(a, 2)
        if ret != 0:
            print("\n>>>>>指令有误，请重新输入")
            continue
        cmd = int(a)
        
        if cmd == 0:
            break
        else:
            if cmd == 1:
                lib.get_system_status()
                time.sleep(2)
            elif cmd == 2:
                if major_mic_id > 5 or major_mic_id < 0:
                    print("\n>>>>>您还未唤醒或设置主麦方向，请唤醒或设置后再进行录音操作\n")
                else:
                    lib.start_to_record_denoised_sound()
                    time.sleep(2)
            elif cmd == 3:
                lib.finish_to_record_denoised_sound()
                time.sleep(2)
            elif cmd == 4:
                lib.start_to_record_original_sound()
                time.sleep(2)
            elif cmd == 5:
                lib.finish_to_record_original_sound()
                time.sleep(2)
            elif cmd == 6:
                if major_mic_id > 5 or major_mic_id < 0:
                    print("\n>>>>>您还未唤醒或设置主麦方向，请唤醒或设置后再进行录音操作\n")
                else:
                    lib.start_to_record_denoised_sound()
                    lib.start_to_record_original_sound()
                    time.sleep(2)
            elif cmd == 7:
                lib.finish_to_record_denoised_sound()
                lib.finish_to_record_original_sound()
                time.sleep(2)
            elif cmd == 8:
                mic_id = 0
                print("\n>>>>>请输入主麦克风id:")
                while True:
                    mic = input().strip()
                    ret = isnumber(mic, 1)
                    if ret != 0 or int(mic) > 5 or int(mic) < 0:
                        print("\n>>>>>请重新输入主麦克风id:")
                    else:
                        break
                mic_id = int(mic)
                led_id = lib.get_led_based_mic_id(mic_id)
                if led_id != -1:
                    ret1 = lib.set_major_mic_id(mic_id)
                    if ret1 != 0:
                        print("\n>>>>>主麦设置失败,请检查主麦id:")
                    ret2 = lib.set_target_led_on(led_id)
                    if ret2 != 0:
                        print("\n>>>>>灯光设置失败,请检查灯光id:")
                time.sleep(2)
            elif cmd == 9:
                lib.get_major_mic_id()
                time.sleep(2)
            elif cmd == 10:
                led_id = 0
                print("\n>>>>>请输入要点亮的灯id,特别地99表示关闭灯光:")
                while True:
                    led = input().strip()
                    ret = isnumber(led, 2)
                    if ret != 0 or not (int(led) <= 11 and int(led) >= 0 or int(led) == 99):
                        print("\n>>>>>请重新输入灯光id:")
                    else:
                        break
                led_id = int(led)
                ret = lib.set_target_led_on(led_id)
                if ret != 0:
                    print("\n>>>>>灯光设置失败,将检测灯光id:")
                time.sleep(2)
            elif cmd == 11:
                print("\n>>>>>请输入唤醒词,4-6个汉字:")
                while True:
                    word = input().strip().encode('utf-8')
                    if len(word) < 12 or len(word) > 18:
                        print("\n>>>>>唤醒词不符合要求,请重新输入\n:")
                    else:
                        break
                lib.set_awake_word(word)
                time.sleep(2)
            elif cmd == 0:
                break
            else:
                print("\n>>>>>指令有误，请重新输入:")
                time.sleep(2)
    
    lib.finish_to_record_denoised_sound()
    lib.finish_to_record_original_sound()
    time.sleep(2)

status = None

def getAudio(audio_length, save_path):
    global major_mic_id
    global DENOISE_SOUND_PATH
    DENOISE_SOUND_PATH = save_path  # 模拟路径
    # 打开麦克风设备
    #lib.hid_close()
    #lib.hid_close()

    # handle = lib.hid_open()
    #handle = lib.hid_open()
    # if not handle:
    #     print("无法打开麦克风设备，请检查设备连接")
    #     return


    # global status
    # status = lib.protocol_proc_init(send_to_usb_device_c, recv_from_usb_device_c, business_proc_callback, err_proc)
    if status == 0:
        print("初始化成功")
    else:
        print("初始化失败")
        return 

    #Direction()
    
    lib.get_system_status()
    
    time.sleep(2)
    lib.start_to_record_denoised_sound()
    print('开始录制,录制时长 ' + str(audio_length) + ' 秒')
    
    time.sleep(audio_length)
   
    print('结束录制,文件保存至 ' + str(DENOISE_SOUND_PATH))
    lib.finish_to_record_denoised_sound()
    time.sleep(2)
    
    
    # 保证麦克风关闭录音
    lib.finish_to_record_denoised_sound()
    lib.finish_to_record_original_sound()
    
    # lib.hid_close()
    time.sleep(2)

def getAudioWoClose(audio_length, save_path):
    global major_mic_id
    global DENOISE_SOUND_PATH
    DENOISE_SOUND_PATH = save_path  # 模拟路径
    # 打开麦克风设备
    #lib.hid_close()
    #lib.hid_close()
    #handle = lib.hid_open()
    # handle = lib.hid_open()
    # if not handle:
    #     print("无法打开麦克风设备，请检查设备连接")
    #     return
    
    # status = lib.protocol_proc_init(send_to_usb_device_c, recv_from_usb_device_c, business_proc_callback, err_proc)
    if status == 0:
        print("初始化成功")
    else:
        print("初始化失败")
        return 

    #Direction()
    
    lib.get_system_status()
    
    time.sleep(2)
    lib.start_to_record_denoised_sound()
    print('开始录制,录制时长 ' + str(audio_length) + ' 秒')
    
    time.sleep(audio_length)
    
    print('结束录制,文件保存至 ' + str(DENOISE_SOUND_PATH))
    lib.finish_to_record_denoised_sound()
    time.sleep(2)
    
    # 保证麦克风关闭录音
    lib.finish_to_record_denoised_sound()
    lib.finish_to_record_original_sound()
    
    #lib.hid_close()
    time.sleep(2)

def activateMic():
    global major_mic_id
    global service
    global close, handle, status

    print("======== 打开麦克风设备 ========")
    # print(count)
    # if count == 0:
    lib.hid_close()
    handle = lib.hid_open()
    
    if not handle:
        print("无法打开麦克风设备，请检查设备连接")
        return
    # if count == 0:
    status = lib.protocol_proc_init(send_to_usb_device_c, recv_from_usb_device_c, business_proc_callback, err_proc)
    
    if status == 0:
        print("初始化成功")
    else:
        print("初始化失败")
        return 
    
    print("======== 启动麦克风 ========")
    lib.get_system_status()
    time.sleep(5)
    lib.get_system_status()
    time.sleep(2)

    print("======== 设置主麦ID ========")
    mic_id = 3
    led_id = lib.get_led_based_mic_id(mic_id)
    if led_id != -1:
        ret1 = lib.set_major_mic_id(mic_id)
        if ret1 != 0:
            print("\n>>>>>主麦设置失败,请检查主麦id:")
            return 
        ret2 = lib.set_target_led_on(led_id)
        if ret2 != 0:
            print("\n>>>>>灯光设置失败,请检查灯光id:")
            return 
        time.sleep(2)
    
    lib.finish_to_record_denoised_sound()
    lib.finish_to_record_original_sound()
    time.sleep(2)

if __name__ == "__main__":
    main()

