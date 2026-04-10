'''媒体处理相关函数'''
import cv2
from moviepy import VideoFileClip, AudioFileClip
import pygame
import uuid
import os
import time
from PIL import Image
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# 从 config 导入配置
from config import CAMERA_INDEX, VIDEO_PREVIEW_WIDTH, VIDEO_PREVIEW_HEIGHT

def get_real_frame():
    '''选择实时摄像头获取一帧图像'''
    # Windows 下优先使用 DirectShow 后端，提高部分设备的打开成功率
    if os.name == "nt":
        cap = cv2.VideoCapture(CAMERA_INDEX, cv2.CAP_DSHOW)
    else:
        cap = cv2.VideoCapture(CAMERA_INDEX)

    if not cap or not cap.isOpened():
        print("未成功打开摄像头")
        # 可以考虑返回一个默认图像或者抛出异常
        return None 

    ret, frame = cap.read()
    cap.release() # 读取一帧后立即释放

    if not ret:
        print("错误: 从视频流读取帧失败。")
        return None
    return frame

def get_video_frame(video_path):
    """
    从指定视频文件路径中读取并返回一帧图像。
    """
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        print(f"无法打开视频文件: {video_path}")
        return None
    
    ret, frame = cap.read()  # 读取一帧图像
    cap.release() # 读取一帧后立即释放

    if not ret:
        # print("已到达视频末尾或无法读取帧") # 在循环读取时再考虑此信息
        return None
    return frame

def play_audio_from_video(video_path, preview_running_flag):
    """从视频文件中提取音频并播放，使用 preview_running_flag 控制播放循环"""
    # 生成唯一的临时音频文件名
    temp_audio_dir = "temp_audio_files"
    os.makedirs(temp_audio_dir, exist_ok=True)
    audio_file_path = os.path.join(temp_audio_dir, f'temp_audio_{uuid.uuid4().hex}.wav')
    
    try:
        video_clip = VideoFileClip(video_path)
        audio_clip = video_clip.audio
        if audio_clip is None:
            print(f"视频 {video_path} 不包含音频轨道。")
            return
        audio_clip.write_audiofile(audio_file_path, codec='pcm_s16le')
        video_clip.close() # 关闭视频文件，释放资源
        audio_clip.close()
        
        print("播放视频声音")
        pygame.mixer.init() # 确保mixer已初始化
        pygame.mixer.music.load(audio_file_path)
        pygame.mixer.music.play()
        
        # 等待播放完成或preview_running_flag为False
        while pygame.mixer.music.get_busy() and preview_running_flag.is_set():
            pygame.time.Clock().tick(10)
            
    except Exception as e:
        print(f"处理或播放音频时出错: {e}")
    finally:
        pygame.mixer.music.stop() # 停止播放
        # pygame.mixer.quit() # 退出mixer可能会影响后续播放，按需调用
        if os.path.exists(audio_file_path):
            try:
                # 尝试多次删除，应对文件被占用的情况
                for _ in range(3):
                    if not pygame.mixer.music.get_busy(): # 确保音乐已停止
                        os.remove(audio_file_path)
                        print(f"临时音频文件 {audio_file_path} 已删除")
                        break
                    time.sleep(0.1) # 短暂等待
                else:
                    if os.path.exists(audio_file_path):
                         print(f"警告: 无法立即删除临时音频文件 {audio_file_path}，可能仍被占用。")
            except Exception as e:
                print(f"删除临时音频文件 {audio_file_path} 失败: {e}")

def show_video_frames_on_canvas(video_path, canvas, update_queue, preview_running_flag):
    '''在GUI的Canvas上实时显示视频文件的帧内容'''
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        # 使用 update_queue 在主线程显示错误消息
        update_queue.put((
            lambda: messagebox.showerror("错误", "无法打开视频文件"), 
            (), 
            {}
        ))
        return

    while preview_running_flag.is_set(): # 使用 Event 对象检查状态
        ret, frame = cap.read()
        if not ret:
            # 视频结束或读取错误
            break 
        
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image = Image.fromarray(frame_rgb)
        # 注意：这里固定了resize，可以考虑从config导入或作为参数传入
        image_for_display = pil_image.resize((VIDEO_PREVIEW_WIDTH, VIDEO_PREVIEW_HEIGHT), Image.Resampling.LANCZOS)
        
        # 将更新任务放入队列，由主线程执行
        update_queue.put((
            canvas.update_image, # 假设 canvas 有一个 update_image 方法
            (image_for_display,),
            {}
        ))
        # 控制帧率，避免过快刷新导致GUI卡顿，可以调整sleep时间
        # pygame.time.Clock().tick(30) # 例如，限制在30fps左右
        time.sleep(1/30) # 大约30fps
        
    cap.release()
    if preview_running_flag.is_set(): # 如果循环是因为视频结束而退出，但标志仍然设置
        print("视频播放完毕或读取完成。")
    else:
        print("视频预览已停止。") 