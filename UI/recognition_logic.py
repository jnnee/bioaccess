'''识别逻辑 (人脸和声纹)'''
import time
import os
import numpy as np
from PIL import Image
import cv2 # 确保导入cv2
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
# 从项目模块导入
from config import (
    DEVICE, REAL_RECOGNIZE_AUDIO_PATH,
    OLD_MIC_RECORD_SECONDS, SAMPLERATE, VOICE_THRESHOLD,
    VERIFICATION_TIMEOUT_SECONDS, VIDEO_PREVIEW_WIDTH, REALTIME_PREVIEW_HEIGHT
)
from media_processing import get_real_frame
from moviepy import AudioFileClip
from moviepy import VideoFileClip

import sounddevice as sd
import soundfile as sf


def record_audio_to_pcm(record_seconds, file_path):
    """使用系统默认麦克风录音并保存为16bit PCM."""
    audio = sd.rec(
        int(record_seconds * SAMPLERATE),
        samplerate=SAMPLERATE,
        channels=1,
        dtype='int16'
    )
    sd.wait()
    sf.write(file_path, audio, SAMPLERATE, subtype='PCM_16', format='RAW')

# 用于人脸检测和识别模型的全局变量 (将在主应用程序中初始化)
face_detector_net = None
arcface_model = None
voice_predictor = None
face_dect_func = None
recognize_face_func = None

def set_models(detector_net, arc_model, predictor_voice, face_detection_function, face_recognition_function):
    """由主应用程序调用以设置模型实例"""
    global face_detector_net, arcface_model, voice_predictor, face_dect_func, recognize_face_func
    face_detector_net = detector_net
    arcface_model = arc_model
    voice_predictor = predictor_voice
    face_dect_func = face_detection_function
    recognize_face_func = face_recognition_function

def recognize_real_voice(app_instance, update_queue):
    print("正在识别采集到的音频...")
    start_time = time.time()
    timestamp = int(time.time() * 1000)
    os.makedirs(REAL_RECOGNIZE_AUDIO_PATH, exist_ok=True)
    file_path = os.path.join(REAL_RECOGNIZE_AUDIO_PATH, f"{timestamp}.pcm")

    time.sleep(1)
    print(1111,app_instance.recognizing)
    
    while app_instance.recognizing:
        if time.time() - start_time >= VERIFICATION_TIMEOUT_SECONDS:
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                update_queue.put(
                    (app_instance.update_voice_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                )
                print("声音识别超时，验证失败。")
                app_instance.verify_timeout()
            break

        if not app_instance.recognizing:
            break

        record_seconds = OLD_MIC_RECORD_SECONDS
        update_queue.put(
            (app_instance.update_voice_label, ("正在采集声音...",), {'prefix': '', 'fg': 'green'})
        )

        print("启动系统默认麦克风录音。")
        record_audio_to_pcm(record_seconds, file_path)
        
        app_instance.getAudiotimes += 1
        update_queue.put(
            (app_instance.update_voice_label, ("采集声音完成",), {'prefix': '', 'fg': 'green'})
        )

        if not os.path.isfile(file_path):
            print(f"文件 {file_path} 不存在，等待文件生成...")
            time.sleep(1)
            continue

        try:
            with open(file_path, 'rb') as pcm_file:
                pcm_data = pcm_file.read()
                pcm_data_numpy = np.frombuffer(pcm_data, dtype=np.int16)
                pcm_data_numpy = pcm_data_numpy.astype(np.float32) / 32768.0
            
            if voice_predictor is None:
                print("错误: voice_predictor 未初始化。")
                update_queue.put((app_instance.update_voice_label, ("语音模型未加载",), {'prefix': '', 'fg': 'red'}))
                time.sleep(2)
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                break

            voice_name, score = voice_predictor.recognition(pcm_data_numpy, threshold=VOICE_THRESHOLD, sample_rate=SAMPLERATE)
            
            try:
                time.sleep(2)
                os.remove(file_path)
                print(f"临时音频文件已删除: {file_path}")
            except OSError as e:
                print(f"删除临时音频文件 {file_path} 失败: {e}")

            if voice_name == 0 and score == 0:
                update_queue.put(
                    (app_instance.update_voice_label, ("声纹数据库为空",), {'prefix': '', 'fg': 'red'})
                )
                if app_instance.face_name == 0:
                    update_queue.put(
                        (app_instance.update_result_label, ("人脸数据库为空",), {'prefix': '', 'fg': 'red'})
                    )
                    if app_instance.recognizing:
                        update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                    update_queue.put((app_instance.show_db_empty_message, (), {}))
                return

            app_instance.voice_name = voice_name
            if voice_name:
                update_queue.put((app_instance.update_voice_label, (voice_name,), {'fg': 'green'}))
            else:
                update_queue.put((app_instance.update_voice_label, ("未识别到用户",), {'prefix': '', 'fg': 'red'}))
            
            if app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0):
                print(f"声音和人脸匹配: {app_instance.face_name}，授权访问。")
                
                update_queue.put((app_instance.update_result_label, (app_instance.face_name,), {'fg': 'green'}))
                update_queue.put((app_instance.update_voice_label, (app_instance.voice_name,), {'fg': 'green'}))

                time.sleep(3)
                
                if app_instance.recognizing:
                     update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                app_instance.verify_success()
                break

        except FileNotFoundError:
            print(f"错误: 音频文件 {file_path} 未找到，即使在检查后也是如此。")
            update_queue.put((app_instance.update_voice_label, ("音频文件读取错误",), {'prefix':'', 'fg': 'red'}))
            time.sleep(1)
        except Exception as e:
            print(f"实时声音识别过程中出错: {e}")
            update_queue.put((app_instance.update_voice_label, (f"识别错误: {e}",), {'prefix':'', 'fg': 'red'}))
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
            break
    print("实时声音识别线程结束。")


def recognize_real_face(app_instance, update_queue):
    print("正在从摄像头识别人脸...")
    start_time = time.time()
    time.sleep(1)
    while app_instance.recognizing:
        if time.time() - start_time >= VERIFICATION_TIMEOUT_SECONDS:
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                update_queue.put(
                    (app_instance.update_result_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                )
                print("人脸识别超时，验证失败。")
                app_instance.verify_timeout()
            break
        
        if not app_instance.recognizing:
            break

        frame = get_real_frame()
        if frame is None:
            update_queue.put(
                (app_instance.update_result_label, ("无法获取摄像头图像",), {'prefix': '', 'fg': 'red'})
            )
            time.sleep(1)
            continue
    # 确保在将OpenCV的BGR图像转换为PIL图像之前，先转换为RGB
        frame_rgb_for_display = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pil_image_full = Image.fromarray(frame_rgb_for_display)
    
        image_for_display = pil_image_full.resize((VIDEO_PREVIEW_WIDTH, REALTIME_PREVIEW_HEIGHT), Image.Resampling.LANCZOS)
        update_queue.put((app_instance.update_canvas_image, (image_for_display,), {}))

        if face_detector_net is None or face_dect_func is None or arcface_model is None or recognize_face_func is None:
            print("错误: 人脸检测或识别模型未初始化。")
            update_queue.put((app_instance.update_result_label, ("人脸模型未加载",), {'prefix': '', 'fg': 'red'}))
            time.sleep(2)
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
            break

        detected_faces_list = face_dect_func(frame, face_detector_net, DEVICE)

        if not detected_faces_list:
            update_queue.put(
                (app_instance.update_result_label, ("未检测到人像",), {'prefix': '', 'fg': 'red'})
            )
            time.sleep(0.1)
            continue
        
        if len(detected_faces_list) > 1:
            update_queue.put(
                (app_instance.update_result_label, ("检测到多个人像",), {'prefix': '', 'fg': 'red'})
            )
            time.sleep(0.1)
            continue
        
        face_to_recognize_np = detected_faces_list[0]
        pil_image_face = Image.fromarray(cv2.cvtColor(face_to_recognize_np, cv2.COLOR_BGR2RGB))

        face_label = recognize_face_func(model=arcface_model, unrecongnized_face=pil_image_face, dataset_path='arcface_pytorch_main/face_embedding_data/user.txt')
        
        if face_label == 0 :
            update_queue.put(
                (app_instance.update_result_label, ("人脸数据库为空",), {'prefix': '', 'fg': 'red'})
            )
            if app_instance.voice_name == 0:
                update_queue.put(
                    (app_instance.update_voice_label, ("声纹数据库为空",), {'prefix': '', 'fg': 'red'})
                )
                if app_instance.recognizing:
                    update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
                update_queue.put((app_instance.show_db_empty_message, (), {}))
            return

        app_instance.face_name = face_label

        if face_label:
            update_queue.put((app_instance.update_result_label, (face_label,), {'fg': 'green'}))
        else:
            update_queue.put((app_instance.update_result_label, ("未识别到用户",), {'prefix': '', 'fg': 'red'}))

        if app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0):
            print(f"人脸和声音匹配: {app_instance.face_name}，授权访问。")
            update_queue.put((app_instance.update_result_label, (app_instance.face_name,), {'fg': 'green'}))
            update_queue.put((app_instance.update_voice_label, (app_instance.voice_name,), {'fg': 'green'}))

            time.sleep(3)
            
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "实时识别"), {}))
            app_instance.verify_success()
            break
        
        time.sleep(0.05)

    print("实时人脸识别线程结束。")


def process_video_audio(app_instance, update_queue, video_path_str):
    print("正在从视频识别音频...")
    start_time = time.time()
    duration = 0
    try:
        with VideoFileClip(video_path_str) as video_for_duration:
            duration = video_for_duration.duration
    except Exception as e:
        print(f"无法获取视频时长: {e}")
        update_queue.put((app_instance.update_voice_label, ("无法处理视频文件",), {'prefix': '', 'fg': 'red'}))
        if app_instance.recognizing:
             update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
        return

    audio_clip_full = None
    try:
        audio_clip_full = AudioFileClip(video_path_str)
        # nbytes=2 表示16位音频，这对于PCM来说很常见。
        # to_soundarray 返回归一化到[-1, 1]的浮点数组
        audio_data = audio_clip_full.to_soundarray(fps=SAMPLERATE, nbytes=2, quantize=False) 
        if audio_data.ndim > 1:
            audio_data = audio_data.mean(axis=1) # 转换为单声道
        # 声纹识别器期望输入为[-1, 1]范围内的float32类型或int16类型。
        # audio_data已经是float类型，如果需要float32，可以执行：audio_data.astype(np.float32)
        # 根据实时处理中的 pcm_data_numpy = pcm_data_numpy.astype(np.float32) / 32768.0，
        # 识别器似乎可以处理[-1, 1]范围内的float32数据。
        
    except Exception as e:
        print(f"从视频提取音频时出错: {e}")
        update_queue.put((app_instance.update_voice_label, ("音频提取失败",), {'prefix': '', 'fg': 'red'}))
        if app_instance.recognizing:
            update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
        if audio_clip_full:
             audio_clip_full.close()
        return
    finally:
        if audio_clip_full:
            audio_clip_full.close()
    print('启动识别前'+str(app_instance.recognizing))
    if app_instance.recognizing:
        if voice_predictor is None:
            print("错误: voice_predictor 未初始化。")
            update_queue.put((app_instance.update_voice_label, ("语音模型未加载",), {'prefix': '', 'fg': 'red'}))
            time.sleep(2)
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            return

        voice_name, score = voice_predictor.recognition(audio_data=audio_data, threshold=VOICE_THRESHOLD, sample_rate=SAMPLERATE)
        
        if voice_name == 0 and score == 0:
            update_queue.put(
                (app_instance.update_voice_label, ("声纹数据库为空",), {'prefix': '', 'fg': 'red'})
            )
            if app_instance.face_name == 0:
                update_queue.put(
                    (app_instance.update_result_label, ("人脸数据库为空",), {'prefix': '', 'fg': 'red'})
                )
                if app_instance.recognizing:
                     update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
                update_queue.put((app_instance.show_db_empty_message, (), {}))
            return

        app_instance.voice_name = voice_name
        if voice_name:
            update_queue.put((app_instance.update_voice_label, (voice_name,), {'fg': 'green'}))
        else:
            update_queue.put((app_instance.update_voice_label, ("未识别到用户",), {'prefix':'', 'fg': 'red'}))

        if app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0):
            print(f"视频音频和人脸匹配: {app_instance.face_name}，授权访问。")
            update_queue.put((app_instance.update_result_label, (app_instance.face_name,), {'fg': 'green'}))
            update_queue.put((app_instance.update_voice_label, (app_instance.voice_name,), {'fg': 'green'}))
            if app_instance.recognizing:
                 update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            app_instance.verify_success()
        elif app_instance.face_name is not None and app_instance.voice_name is not None and app_instance.face_name != app_instance.voice_name:
            print(f"视频音频 ({app_instance.voice_name}) 和人脸 ({app_instance.face_name}) 不匹配。")

    print("视频音频识别线程结束。")
    current_time = time.time()
    timeout_value = duration if isinstance(duration, (int, float)) and duration > 0 else VERIFICATION_TIMEOUT_SECONDS

    if app_instance.recognizing and (current_time - start_time < timeout_value):
        pass # 仍在时间内，让人脸识别继续或让主超时处理
    elif app_instance.recognizing: # 音频处理完成，对于音频部分似乎已超时或视频结束
        if not (app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0)):
            if app_instance.recognizing: # 在设置状态和验证超时之前再次检查
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
                update_queue.put(
                    (app_instance.update_result_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                )
                app_instance.verify_timeout()
        elif app_instance.recognizing: 
             update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))


def process_video_frames(app_instance, update_queue, video_path_str):
    print("正在从视频识别人脸...")
    start_time = time.time()
    video_actual_duration = 0
    try:
        with VideoFileClip(video_path_str) as video_for_duration:
            video_actual_duration = video_for_duration.duration
            print(f"视频总时长: {video_actual_duration:.2f} 秒")
    except Exception as e:
        print(f"无法获取视频时长: {e}")
        update_queue.put((app_instance.update_result_label, ("无法处理视频文件",), {'prefix': '', 'fg': 'red'}))
        if app_instance.recognizing:
            update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
        return

    cap = cv2.VideoCapture(video_path_str)
    if not cap.isOpened():
        update_queue.put((app_instance.update_result_label, ("无法打开视频文件进行人脸识别",), {'prefix': '', 'fg': 'red'}))
        if app_instance.recognizing:
             update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
        return

    frame_processed_count = 0
    effective_timeout = min(max(video_actual_duration, 5), VERIFICATION_TIMEOUT_SECONDS) if video_actual_duration > 0 else VERIFICATION_TIMEOUT_SECONDS

    while app_instance.recognizing:
        current_loop_time = time.time()
        if current_loop_time - start_time >= effective_timeout:
            if app_instance.recognizing:
                if not (app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0)):
                    print("验证失败。")
                    update_queue.put(
                        (app_instance.update_result_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                    )
                    if not app_instance.verification_done: app_instance.verify_timeout() # Avoid double call
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            break

        if not app_instance.recognizing:
            break

        ret, frame = cap.read()
        if not ret:
            print("视频帧读取完毕。")
            if app_instance.recognizing:
                if not (app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0)):
                    print("视频结束，但未成功匹配。")
                    update_queue.put(
                        (app_instance.update_result_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                    )
                    if not app_instance.verification_done: app_instance.verify_timeout()
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            break

        if face_detector_net is None or face_dect_func is None or arcface_model is None or recognize_face_func is None:
            print("错误: 人脸检测或识别模型未初始化。")
            update_queue.put((app_instance.update_result_label, ("人脸模型未加载",), {'prefix': '', 'fg': 'red'}))
            time.sleep(2)
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            break
        
        detected_faces_list = face_dect_func(frame, face_detector_net, DEVICE)
        frame_processed_count += 1

        if not detected_faces_list:
            if frame_processed_count % 30 == 0:
                 update_queue.put(
                    (app_instance.update_result_label, ("处理中，暂未检测到人像",), {'prefix': '', 'fg': 'red'})
                )
            time.sleep(1/60)
            continue
        
        if len(detected_faces_list) > 1:
            update_queue.put(
                (app_instance.update_result_label, ("检测到多个人像",), {'prefix': '', 'fg': 'red'})
            )
            time.sleep(0.1)
            continue
            
        face_to_recognize_np = detected_faces_list[0]
        pil_image_face = Image.fromarray(cv2.cvtColor(face_to_recognize_np, cv2.COLOR_BGR2RGB))

        face_label = recognize_face_func(model=arcface_model, unrecongnized_face=pil_image_face, dataset_path='arcface_pytorch_main/face_embedding_data/user.txt')

        if face_label == 0:
            update_queue.put(
                (app_instance.update_result_label, ("人脸数据库为空",), {'prefix': '', 'fg': 'red'})
            )
            if app_instance.voice_name == 0:
                update_queue.put(
                    (app_instance.update_voice_label, ("声纹数据库为空",), {'prefix': '', 'fg': 'red'})
                )
                if app_instance.recognizing:
                    update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
                update_queue.put((app_instance.show_db_empty_message, (), {}))
            cap.release()
            return

        app_instance.face_name = face_label
        if face_label:
            update_queue.put((app_instance.update_result_label, (face_label,), {'fg': 'green'}))
        else:
            update_queue.put((app_instance.update_result_label, ("未识别到用户",), {'prefix':'', 'fg': 'red'}))

        if app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0):
            print(f"视频人脸和音频匹配: {app_instance.face_name}，授权访问。")
            update_queue.put((app_instance.update_result_label, (app_instance.face_name,), {'fg': 'green'}))
            update_queue.put((app_instance.update_voice_label, (app_instance.voice_name,), {'fg': 'green'}))
            
            time.sleep(3)
            
            if app_instance.recognizing:
                update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
            if not app_instance.verification_done: app_instance.verify_success() # Avoid double call
            break
        
        time.sleep(0.03)

    cap.release()
    print("视频人脸识别线程结束。")
    if app_instance.recognizing:
        if not (app_instance.face_name == app_instance.voice_name and app_instance.face_name not in (None, 0)):
            print("视频人脸识别完成，但未成功匹配。")
            if not app_instance.verification_done:
                update_queue.put(
                    (app_instance.update_result_label, ("核验不通过",), {'prefix': '', 'fg': 'red'})
                )
                app_instance.verify_timeout()
        update_queue.put((app_instance.set_recognizing_status, (False, "开始识别"), {}))
