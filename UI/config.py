'''配置、路径和常量'''
import torch

# -------------------------------#
#   设备配置
# -------------------------------#
# 检查指定的GPU是否可用
GPU_ID = 0
if torch.cuda.is_available() and GPU_ID < torch.cuda.device_count():
    DEVICE = torch.device(f'cuda:{GPU_ID}')
else:
    print(f"GPU {GPU_ID} 不可用，将使用 CPU。")
    DEVICE = torch.device('cpu')

# -------------------------------#
#   模型路径
# -------------------------------#
FACEBOXES_WEIGHTS = 'FaceBoxes_pytorch_master/weights/FaceBoxes.pth'
VOICE_RECOGNITION_CONFIG = 'VoiceprintRecognition/configs/tdnn.yml'
VOICE_RECOGNITION_AUDIO_DB = 'VoiceprintRecognition/audio_db'
VOICE_RECOGNITION_MODEL_PATH = 'VoiceprintRecognition/models/TDNN_big/best_model'
FACE_EMBEDDING_USER_TXT = 'arcface_pytorch_main/face_embedding_data/user.txt'

# -------------------------------#
#   摄像头配置 (PC)
# -------------------------------#
CAMERA_INDEX = 0

# -------------------------------#
#   音频配置
# -------------------------------#
SAMPLERATE = 16000
NUMFRAMES = 1024
INFER_TIME_SECONDS = 4  # 识别使用时间，单位秒
INFER_LEN = int(SAMPLERATE * INFER_TIME_SECONDS / NUMFRAMES) # 模型输入长度
REAL_RECOGNIZE_AUDIO_PATH = "realrecongnize" # 实时识别音频保存路径
OLD_MIC_RECORD_SECONDS = 5 # 录制时长

# -------------------------------#
#   识别阈值
# -------------------------------#
VOICE_THRESHOLD = 0.18  # 判断声音是否为一个人的阈值

# -------------------------------#
#   其他路径
# -------------------------------#
DATABASE_PATH = "database" # 用户数据存储路径（包含人脸图片和PCM音频）
SERIAL_PORT_LIGHT = 'COM3' # Windows 示例串口

# -------------------------------#
#   UI 相关
# -------------------------------#
VIDEO_PREVIEW_WIDTH = 640
VIDEO_PREVIEW_HEIGHT = 600 # 视频预览区域高度 
REALTIME_PREVIEW_HEIGHT = 480 # 实时摄像头预览高度

VERIFICATION_TIMEOUT_SECONDS = 20 # 核验超时时间（秒）

# -------------------------------#
#   人脸注册相关
# -------------------------------#
MAX_FACES_TO_REGISTER = 3 # 注册时保存的人脸图片数量
FACE_DETECTION_FRAME_INTERVAL = 10 # 视频注册时，每隔多少帧检测一次人脸 