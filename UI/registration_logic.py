'''用户注册逻辑 (人脸和声纹)'''
import time
import os
import numpy as np
from PIL import Image, UnidentifiedImageError
import cv2
import shutil
import uuid # 用于生成唯一临时文件名
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

# 从项目模块导入
from config import (
    DEVICE, REAL_RECOGNIZE_AUDIO_PATH,
    OLD_MIC_RECORD_SECONDS, SAMPLERATE, DATABASE_PATH, 
    FACE_EMBEDDING_USER_TXT, MAX_FACES_TO_REGISTER, 
    FACE_DETECTION_FRAME_INTERVAL, VOICE_RECOGNITION_AUDIO_DB,
    VIDEO_PREVIEW_WIDTH,REALTIME_PREVIEW_HEIGHT,VIDEO_PREVIEW_HEIGHT
)
from utils import crop_img, load_user_embeddings, save_user_embeddings # 修改后：导入新的工具函数
from media_processing import get_real_frame # 用于实时人脸注册
from moviepy import AudioFileClip, VideoFileClip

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

# 模型相关的全局变量 (将在主应用程序中初始化)
face_detector_net_reg = None
arcface_model_reg = None
voice_predictor_reg = None
face_dect_func_reg = None

def set_registration_models(detector_net, arc_model, predictor_voice, face_detection_function):
    """由主应用程序调用以设置模型实例"""
    global face_detector_net_reg, arcface_model_reg, voice_predictor_reg, face_dect_func_reg
    face_detector_net_reg = detector_net
    arcface_model_reg = arc_model
    voice_predictor_reg = predictor_voice
    face_dect_func_reg = face_detection_function
    print("注册模块的模型已设置。")

def register_audio_from_video(app_instance, update_queue, video_path, username):
    print(f"开始从视频为用户 '{username}' 注册音频...")
    try:
        if not voice_predictor_reg:
            print("错误: 声音注册模型的 voice_predictor_reg 未初始化。")
            update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))
            return

        # 提取音频
        with AudioFileClip(video_path) as audio_clip:
            # 确保音频以期望的采样率处理
            audio_data = audio_clip.to_soundarray(fps=SAMPLERATE, nbytes=2, quantize=False)
            if audio_data.ndim > 1:
                audio_data = audio_data.mean(axis=1) # 转为单声道
        
        # 注册声纹 (MVectorPredictor 的 register方法需要音频数据和用户名)
        # 假设 register内部处理了与 audio_db 的交互
        success = voice_predictor_reg.register(audio_data=audio_data, user_name=username)

        if success:
            print(f"用户 '{username}' 的声纹已成功从视频注册。")
            update_queue.put((app_instance.update_voice_label, (f"{username}: 音频注册成功",), {'fg': 'blue'}))
            update_queue.put((app_instance.mark_audio_registered, (), {}))
        else:
            print(f"用户 '{username}' 的声纹从视频注册失败。")
            update_queue.put((app_instance.update_voice_label, (f"{username}: 音频注册失败",), {'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))

    except Exception as e:
        print(f"从视频注册音频时发生错误: {e}")
        update_queue.put((app_instance.update_voice_label, (f"音频注册错误: {e}",), {'fg': 'red'}))
        update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))
    print(f"用户 '{username}' 的视频音频注册线程结束。")

def register_audio_from_realtime(app_instance, update_queue, username):
    print(f"开始为用户 '{username}' 进行实时音频注册...")
    temp_audio_dir = "temp_reg_audio"
    os.makedirs(temp_audio_dir, exist_ok=True)
    # 使用UUID确保临时文件名唯一，避免潜在的冲突
    temp_pcm_filename = f"{username}_{uuid.uuid4().hex}.pcm"
    temp_file_path = os.path.join(temp_audio_dir, temp_pcm_filename)

    try:
        if not voice_predictor_reg:
            print("错误: 声音注册模型的 voice_predictor_reg 未初始化。")
            update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))
            return

        record_seconds = OLD_MIC_RECORD_SECONDS # 使用配置中的时长
        update_queue.put((app_instance.update_voice_label, ("正在采集注册音频...",), {'fg': 'blue'}))

        print(f"使用系统默认麦克风为 '{username}' 录制音频到 {temp_file_path}")
        record_audio_to_pcm(record_seconds, temp_file_path)

        update_queue.put((app_instance.update_voice_label, ("音频采集完成，正在处理...",), {'fg': 'blue'}))

        if not os.path.exists(temp_file_path) or os.path.getsize(temp_file_path) == 0:
            print(f"错误: 录制的音频文件 {temp_file_path} 未创建或为空。")
            raise FileNotFoundError(f"录制的音频文件 {temp_file_path} 未创建或为空。")

        with open(temp_file_path, 'rb') as pcm_file:
            pcm_data = pcm_file.read()
        
        # 将PCM数据转换为 MVectorPredictor期望的格式 (通常是 float32 numpy array, normalized)
        audio_data_np = np.frombuffer(pcm_data, dtype=np.int16)
        audio_data_np = audio_data_np.astype(np.float32) / 32768.0 # 归一化到 [-1, 1]

        success = voice_predictor_reg.register(audio_data=audio_data_np, user_name=username)

        if success:
            print(f"用户 '{username}' 的声纹已成功从实时音频注册。")
            update_queue.put((app_instance.update_voice_label, (f"{username}: 音频注册成功",), {'fg': 'blue'}))
            update_queue.put((app_instance.mark_audio_registered, (), {}))
            # 注册成功后可以删除临时文件
            try:
                os.remove(temp_file_path)
                print(f"临时注册音频文件 {temp_file_path} 已删除。")
            except OSError as e_del:
                print(f"删除临时注册音频文件 {temp_file_path} 失败: {e_del}")
        else:
            print(f"用户 '{username}' 的声纹从实时音频注册失败。")
            update_queue.put((app_instance.update_voice_label, (f"{username}: 音频注册失败",), {'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))
            # 注册失败也尝试删除临时文件
            if os.path.exists(temp_file_path):
                try:
                    os.remove(temp_file_path)
                except OSError:
                    pass # 如果删除失败则忽略

    except Exception as e:
        print(f"实时注册音频时发生错误: {e}")
        update_queue.put((app_instance.update_voice_label, (f"音频注册错误: {e}",), {'fg': 'red'}))
        update_queue.put((app_instance.registration_error_occurred, (), {'is_audio': True}))
        if os.path.exists(temp_file_path) and 'success' not in locals(): #确保如果中途出错也删除
             try:
                os.remove(temp_file_path)
             except OSError:
                pass
    print(f"用户 '{username}' 的实时音频注册线程结束。")

def register_faces_from_video(app_instance, update_queue, video_path, username):
    print(f"开始从视频为用户 '{username}' 注册人脸...")
    user_face_dir = os.path.join(DATABASE_PATH, username, "face")
    os.makedirs(user_face_dir, exist_ok=True)

    try:
        if not face_detector_net_reg or not arcface_model_reg or not face_dect_func_reg:
            print("错误: 人脸注册模型未完全初始化。")
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return

        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"无法打开视频文件: {video_path}")
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return

        embeddings_list = []
        saved_face_count = 0
        frame_count = 0

        while saved_face_count < MAX_FACES_TO_REGISTER and app_instance.registering:
            ret, frame = cap.read()
            if not ret:
                print("视频帧读取完毕或无法读取更多帧。")
                break
            
            frame_count += 1
            if frame_count % FACE_DETECTION_FRAME_INTERVAL != 0:
                continue # 跳过一些帧以加快处理速度并获取不同姿态

            update_queue.put((app_instance.update_result_label, (f"已存 {saved_face_count} 张人脸",), {'prefix': '注册进度: ', 'fg': 'blue'}))
            
            # 使用传递的函数进行人脸检测
            # face_dect_func_reg(frame, net, device) 返回检测到的人脸列表 (numpy arrays)
            detected_faces_np = face_dect_func_reg(frame, face_detector_net_reg, DEVICE)

            if detected_faces_np and len(detected_faces_np) == 1: # 只处理单人脸帧
                face_np = detected_faces_np[0]
                try:
                    pil_face_image = Image.fromarray(face_np)
                except Exception as e_conv:
                    print(f"转换检测到的人脸图像时出错: {e_conv}")
                    continue
                
                try:
                    # 正确调用：将 pil_face_image作为关键字参数 image 传递
                    embedding = arcface_model_reg.get_embedding(image=pil_face_image)[0]
                    if embedding is not None :
                        embeddings_list.append(embedding)
                        
                        face_filename = os.path.join(user_face_dir, f"{username}_face_{saved_face_count + 1}.jpg")
                        pil_face_image.save(face_filename)
                        print(f"已保存人脸图片: {face_filename}")
                        saved_face_count += 1
                    else:
                        print("未能从人脸图像中提取有效的嵌入向量。")
                except Exception as e_embed:
                    print(f"提取人脸嵌入或保存图片时出错: {e_embed}")
            elif detected_faces_np and len(detected_faces_np) > 1:
                print("注册帧中检测到多个人脸，跳过此帧。")
            else:
                # print("当前帧未检测到人脸。")
                pass
            
            time.sleep(0.01) # 短暂休眠，避免CPU占用过高

        cap.release()

        if not embeddings_list or saved_face_count == 0:
            print(f"未能从视频中为用户 '{username}' 提取足够的人脸特征。")
            update_queue.put((app_instance.update_result_label, ("未提取到有效人脸",), {'prefix':'注册: ', 'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return

        final_embedding = np.mean(embeddings_list, axis=0)
        
        # 加载现有的人脸特征
        all_user_embeddings = load_user_embeddings(FACE_EMBEDDING_USER_TXT)
        
        # 添加或更新当前用户的人脸特征
        if isinstance(final_embedding, np.ndarray):
            all_user_embeddings[username] = final_embedding.tolist() # 确保是列表
        elif isinstance(final_embedding, list):
            all_user_embeddings[username] = final_embedding
        else:
            print(f"错误: 用户 '{username}' 的最终特征向量类型不受支持: {type(final_embedding)}，无法保存。")
            update_queue.put((app_instance.update_result_label, ("特征向量类型错误",), {'prefix':'注册: ', 'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return
            
        # 保存更新后的所有人脸特征
        save_user_embeddings(FACE_EMBEDDING_USER_TXT, all_user_embeddings)

        print(f"用户 '{username}' 的人脸特征已成功从视频注册并保存到 {FACE_EMBEDDING_USER_TXT}。")
        update_queue.put((app_instance.update_result_label, (f"{username}: 人脸注册成功",), {'fg': 'blue'}))
        update_queue.put((app_instance.mark_face_registered, (), {}))

    except Exception as e:
        print(f"从视频注册人脸时发生错误: {e}")
        update_queue.put((app_instance.update_result_label, (f"人脸注册错误: {e}",), {'fg': 'red'}))
        update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
    print(f"用户 '{username}' 的视频人脸注册线程结束。")

def register_faces_from_realtime(app_instance, update_queue, username):
    print(f"开始为用户 '{username}' 进行实时人脸注册...")
    user_face_dir = os.path.join(DATABASE_PATH, username, "face")
    os.makedirs(user_face_dir, exist_ok=True)
    try:
        if not face_detector_net_reg or not arcface_model_reg or not face_dect_func_reg:
            print("错误: 人脸注册模型未完全初始化。")
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return

        embeddings_list = []
        saved_face_count = 0
        # 给用户一些时间准备，或者通过UI提示开始采集
        #update_queue.put((app_instance.show_message, ("实时人脸注册", f"准备为用户 '{username}' 采集 {MAX_FACES_TO_REGISTER} 张人脸图像。请正对摄像头。"), {}))
        # time.sleep(2) # 短暂延迟让用户准备

        # 尝试采集大约10-15秒，或者直到收集到足够数量的人脸
        start_time = time.time()
        max_collection_time = 10 # 秒
        pil_face_image = None
        while saved_face_count < MAX_FACES_TO_REGISTER and (time.time() - start_time) < max_collection_time and app_instance.registering:

            
            frame = get_real_frame() # 从实时摄像头获取帧
            if frame is None:
                update_queue.put((app_instance.update_result_label, ("无法获取摄像头图像",), {'prefix': '注册: ', 'fg': 'red'}))
                time.sleep(0.5)
                continue
            # 在Canvas上显示预览 
            frame_rgb_display = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image_display = Image.fromarray(frame_rgb_display)
            # 调整大小以适应Canvas，如果需要
            image_for_display = pil_image_display.resize((VIDEO_PREVIEW_WIDTH, REALTIME_PREVIEW_HEIGHT), Image.Resampling.LANCZOS)
            update_queue.put((app_instance.update_canvas_image, (image_for_display,), {}))
            
            update_queue.put((app_instance.update_result_label, (f"已采集 {saved_face_count}/{MAX_FACES_TO_REGISTER} 张人脸...",), {'prefix': '注册进度: ', 'fg': 'blue'}))

            detected_faces_np = face_dect_func_reg(frame, face_detector_net_reg, DEVICE)

            if detected_faces_np and len(detected_faces_np) == 1:
                face_np = detected_faces_np[0]
                try:
                    pil_face_image = Image.fromarray(face_np)
                    embedding = arcface_model_reg.get_embedding(image=pil_face_image)[0]
                    if embedding is not None:
                        embeddings_list.append(embedding)
                        face_filename = os.path.join(user_face_dir, f"{username}_face_{saved_face_count + 1}.jpg")
                        pil_face_image = Image.fromarray(face_np)
                        pil_face_image.save(face_filename)
                        print(f"已保存人脸图片: {face_filename}")
                        saved_face_count += 1
                        time.sleep(0.5) # 保存一张后稍微停顿，给用户调整姿态的时间
                    else:
                        print("未能从人脸图像中提取有效的嵌入向量(实时)。")
                except Exception as e_embed_realtime:
                    print(f"实时提取人脸嵌入或保存图片时出错: {e_embed_realtime}")
            elif detected_faces_np and len(detected_faces_np) > 1:
                print("实时注册帧中检测到多个人脸，请确保只有一人在画面中。")
                update_queue.put((app_instance.update_result_label, ("检测到多个人脸!",), {'prefix': '注册: ', 'fg': 'red'}))
                time.sleep(0.5)
            else:
                print("实时注册帧未检测到人脸。")
                update_queue.put((app_instance.update_result_label, ("未检测到人脸",), {'prefix': '注册: ', 'fg': 'red'}))
                time.sleep(0.2)
            
            # 检查是否仍在注册模式
            if not app_instance.registering:
                print("实时人脸注册被外部停止。")
                break

        if not embeddings_list or saved_face_count == 0:
            print(f"未能从实时输入中为用户 '{username}' 提取足够的人脸特征。")
            update_queue.put((app_instance.update_result_label, ("未提取到有效人脸",), {'prefix':'注册: ', 'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return
        
        final_embedding = np.mean(embeddings_list, axis=0)
        
        # 加载现有的人脸特征
        all_user_embeddings = load_user_embeddings(FACE_EMBEDDING_USER_TXT)
        
        # 添加或更新当前用户的人脸特征
        if isinstance(final_embedding, np.ndarray):
            all_user_embeddings[username] = final_embedding.tolist() # 确保是列表
        elif isinstance(final_embedding, list):
            all_user_embeddings[username] = final_embedding
        else:
            print(f"错误: 用户 '{username}' 的最终特征向量类型不受支持: {type(final_embedding)}，无法保存。")
            update_queue.put((app_instance.update_result_label, ("特征向量类型错误",), {'prefix':'注册: ', 'fg': 'red'}))
            update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
            return

        # 保存更新后的所有人脸特征
        save_user_embeddings(FACE_EMBEDDING_USER_TXT, all_user_embeddings)

        print(f"用户 '{username}' 的人脸特征已成功从实时输入注册并保存到 {FACE_EMBEDDING_USER_TXT}。")
        update_queue.put((app_instance.update_result_label, (f"{username}: 人脸注册成功",), {'fg': 'blue'}))
        update_queue.put((app_instance.mark_face_registered, (), {}))
        update_queue.put((app_instance.show_message, ("注册完成", f"用户 '{username}' 的人脸注册已完成。"), {}))

    except Exception as e:
        print(f"实时注册人脸时发生错误: {e}")
        update_queue.put((app_instance.update_result_label, (f"人脸注册错误: {e}",), {'fg': 'red'}))
        update_queue.put((app_instance.registration_error_occurred, (), {'is_face': True}))
    print(f"用户 '{username}' 的实时人脸注册线程结束。")

# 辅助函数，用于确保DATABASE_PATH下的用户文件夹存在
# (如果 voice_predictor.register_user 或其他逻辑不创建它们)
def ensure_user_database_folder(username):
    user_specific_path = os.path.join(DATABASE_PATH, username)
    os.makedirs(user_specific_path, exist_ok=True)
    # 可以进一步创建子目录，如 face, voice_raw_pcm 等
    os.makedirs(os.path.join(user_specific_path, "face"), exist_ok=True)
    os.makedirs(os.path.join(user_specific_path, "voice_pcm"), exist_ok=True)
    return user_specific_path 