'''生物特征认证系统GUI主程序文件'''
import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog, scrolledtext
import threading
import queue
import os
import sys
import time
from PIL import Image, ImageTk
# # 获取当前脚本的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# 导入配置和常量
from UI.config import (
    DEVICE, FACEBOXES_WEIGHTS, VOICE_RECOGNITION_CONFIG,
    VOICE_RECOGNITION_AUDIO_DB, VOICE_RECOGNITION_MODEL_PATH,
    VIDEO_PREVIEW_WIDTH, VIDEO_PREVIEW_HEIGHT,
    DATABASE_PATH
)

# 导入工具函数
from UI.utils import TextRedirector, lighting

# 导入媒体处理函数
from UI.media_processing import (
    play_audio_from_video, 
    show_video_frames_on_canvas
)

# 导入识别逻辑函数
from UI.recognition_logic import (
    set_models as set_recognition_models,
    recognize_real_voice,
    recognize_real_face,
    process_video_audio,
    process_video_frames
)

# 导入注册逻辑函数
from UI.registration_logic import (
    #set_model_voice,
    set_registration_models,
    register_audio_from_video,
    register_audio_from_realtime,
    register_faces_from_video,
    register_faces_from_realtime,
    ensure_user_database_folder
)

# 导入用户管理逻辑函数
from UI.user_management_logic import (
    load_users_to_listbox,
    delete_user
)

# FaceBoxes 模型导入
from FaceBoxes_pytorch_master.models.faceboxes import FaceBoxes
from FaceBoxes_pytorch_master.predict import load_model as load_faceboxes_model
from FaceBoxes_pytorch_master.predict import predict_num as face_detect_func # 更正后的名称

# ArcFace 模型导入
from arcface_pytorch_main.arcface import Arcface
from arcface_pytorch_main.recognize_face import recognize_face as arcface_recognize_face

# VoiceprintRecognition 模型导入
from VoiceprintRecognition.mvector.predict import MVectorPredictor

try:
    import pygame
    pygame.mixer.init() # 初始化pygame的mixer模块，用于音频播放
except ImportError:
    print("警告: Pygame 未找到。音频播放功能将不可用。")
    pygame = None 
except Exception as e:
    print(f"初始化 pygame.mixer 时出错: {e}。音频播放功能可能不可用。")
    pygame = None 

class BioAccessSystemGUI:
    def __init__(self, root_tk):
        self.root = root_tk
        self.root.title("生物特征认证门禁系统")
        self.root.geometry("1200x800")

        self.recognizing = False
        self.registering = False
        self.preview_running_event = threading.Event()
        self.face_name = None
        self.voice_name = None
        self.register_face_completed = False
        self.register_voice_completed = False
        self.getAudiotimes = 0
        self.update_queue = queue.Queue()
        self.verification_timeout_light_open = False
        self.verification_success_light_open = False
        self.verification_done = False
        self.video_path_var = tk.StringVar()

        self.load_all_models()
        self.create_widgets()

        sys.stdout = TextRedirector(self.console_text, sys.stdout)
        sys.stderr = TextRedirector(self.console_text, sys.stderr)
        self.check_ui_update_queue()

    def load_all_models(self):
        print("正在加载模型...")
        try:
            self.faceboxes_net = FaceBoxes(phase='test', size=None, num_classes=2)
            self.faceboxes_net = load_faceboxes_model(self.faceboxes_net, FACEBOXES_WEIGHTS, False)
            self.faceboxes_net.eval()
            self.faceboxes_net = self.faceboxes_net.to(DEVICE)
            print("FaceBoxes 模型加载成功。")
        except Exception as e:
            print(f"FaceBoxes 模型加载失败: {e}")
            messagebox.showerror("模型错误", f"FaceBoxes 模型加载失败: {e}")
            self.faceboxes_net = None

        try:
            self.arcface_model = Arcface()
            print("ArcFace 模型加载成功。")
        except Exception as e:
            print(f"ArcFace 模型加载失败: {e}")
            messagebox.showerror("模型错误", f"ArcFace 模型加载失败: {e}")
            self.arcface_model = None

        try:
            self.voice_predictor = MVectorPredictor(
                configs=VOICE_RECOGNITION_CONFIG,
                audio_db_path=VOICE_RECOGNITION_AUDIO_DB,
                model_path=VOICE_RECOGNITION_MODEL_PATH
            )
            print("MVector 声纹识别模型加载成功。")
        except Exception as e:
            print(f"MVector 声纹识别模型加载失败: {e}")
            messagebox.showerror("模型错误", f"MVector 模型加载失败: {e}")
            self.voice_predictor = None

        if self.faceboxes_net and self.arcface_model and self.voice_predictor:
            set_recognition_models(
                self.faceboxes_net, 
                self.arcface_model, 
                self.voice_predictor, 
                face_detect_func, # 更正：传递实际的函数
                arcface_recognize_face 
            )
            set_registration_models(
                self.faceboxes_net,
                self.arcface_model,
                self.voice_predictor,
                face_detect_func # 更正：传递实际的函数
            )
            print("模型已成功传递给逻辑模块。")
        else:
            print("部分或全部模型加载失败，识别和注册功能可能受限。")
            messagebox.showwarning("模型警告", "部分模型未能加载，功能可能不完整。")

    def create_widgets(self):
        left_frame = tk.Frame(self.root)
        left_frame.pack(side=tk.LEFT, padx=10, pady=5, fill=tk.Y)

        top_button_frame = tk.Frame(left_frame)
        top_button_frame.pack(pady=10)

        tk.Button(top_button_frame, text="选择视频文件", command=self.select_video_file).grid(row=0, column=0, padx=5)
        self.video_rec_button = tk.Button(top_button_frame, text="开始识别", command=self.toggle_recognize_from_video)
        self.video_rec_button.grid(row=0, column=1, padx=5)

        tk.Entry(left_frame, textvariable=self.video_path_var, width=50, state='readonly').pack(pady=10)

        middle_button_frame = tk.Frame(left_frame)
        middle_button_frame.pack(pady=5)

        self.realtime_rec_button = tk.Button(middle_button_frame, text="实时识别", command=self.toggle_recognize_realtime)
        self.realtime_rec_button.grid(row=0, column=0, padx=5)
        tk.Button(middle_button_frame, text="用户注册", command=self.initiate_registration).grid(row=0, column=1, padx=5)
        tk.Button(middle_button_frame, text="管理用户", command=self.manage_users_window).grid(row=0, column=2, padx=5)

        self.control_frame = tk.LabelFrame(left_frame, text="运行日志")
        self.control_frame.pack(pady=10, fill=tk.BOTH, expand=True)
        self.console_text = scrolledtext.ScrolledText(self.control_frame, width=60, height=20, state='disabled', bg='black', fg='white', wrap='word')
        self.console_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        right_frame = tk.Frame(self.root)
        right_frame.pack(side=tk.RIGHT, padx=5, pady=10, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(right_frame, width=VIDEO_PREVIEW_WIDTH, height=VIDEO_PREVIEW_HEIGHT, bg="lightgray")
        self.canvas.pack(pady=5)
        self.canvas.update_image = self.update_canvas_image 

        status_frame = tk.Frame(right_frame)
        status_frame.pack(fill=tk.X, pady=5)

        self.voice_label = tk.Label(status_frame, text="语音识别结果: --", font=('Helvetica', 18))
        self.voice_label.pack(pady=2)
        self.result_label = tk.Label(status_frame, text="人脸识别结果: --", font=('Helvetica', 18))
        self.result_label.pack(pady=2)

    def check_ui_update_queue(self):
        try:
            while True:
                func, args, kwargs = self.update_queue.get_nowait()
                func(*args, **kwargs)
        except queue.Empty:
            pass
        except Exception as e:
            print(f"处理UI更新队列时出错: {e}")
        self.root.after(100, self.check_ui_update_queue)

    def update_canvas_image(self, pil_image):
        try:
            self.canvas.photo = ImageTk.PhotoImage(pil_image)
            self.canvas.create_image(0, 0, anchor=tk.NW, image=self.canvas.photo)
        except Exception as e:
            print(f"更新画布图像时出错: {e}")

    def select_video_file(self):
        if self.recognizing or self.registering:
            messagebox.showwarning("操作受限", "正在进行识别或注册任务，请先停止。")
            return
        file_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.flv *.mkv *.mov")])
        if file_path:
            self.video_path_var.set(file_path)
            self.reset_labels()
            self.start_video_preview_thread(file_path) 

    def start_video_preview_thread(self, video_path):
        if not pygame:
            print("Pygame 不可用，无法播放视频预览的音频。")
            self.preview_running_event.set()
            self.video_preview_thread = threading.Thread(
                target=show_video_frames_on_canvas, 
                args=(video_path, self.canvas, self.update_queue, self.preview_running_event),
                daemon=True
            )
            self.video_preview_thread.start()
            return

        self.stop_all_previews_and_recognitions()
        self.preview_running_event.set()

        self.audio_thread = threading.Thread(
            target=play_audio_from_video, 
            args=(video_path, self.preview_running_event), 
            daemon=True
        )
        self.audio_thread.start()

        self.video_preview_thread = threading.Thread(
            target=show_video_frames_on_canvas, 
            args=(video_path, self.canvas, self.update_queue, self.preview_running_event),
            daemon=True
        )
        self.video_preview_thread.start()

    def stop_all_previews_and_recognitions(self):
        print("正在停止所有预览和识别/注册线程...")
        self.preview_running_event.clear()
        self.recognizing = False 
        self.registering = False 

        threads_to_join = [
            getattr(self, 'audio_thread', None),
            getattr(self, 'video_preview_thread', None),
            getattr(self, 'face_recognition_thread', None),
            getattr(self, 'voice_recognition_thread', None),
            getattr(self, 'face_registration_thread', None),
            getattr(self, 'voice_registration_thread', None)
        ]

        for thread in threads_to_join:
            if thread and thread.is_alive():
                print(f"正在等待线程 {thread.name} 停止...")
                thread.join(timeout=1.0) # 短暂超时
        
        if pygame and pygame.mixer.music.get_busy():
            pygame.mixer.music.stop()

        self.video_rec_button.config(text="开始识别")
        self.realtime_rec_button.config(text="实时识别")
        print("所有线程已收到停止信号。")
        self.reset_recognition_state()

    def set_recognizing_status(self, status, button_text_key=None):
        self.recognizing = status
        if button_text_key == "实时识别":
            self.realtime_rec_button.config(text="实时识别" if not status else "结束识别")
        elif button_text_key == "开始识别": 
            self.video_rec_button.config(text="开始识别" if not status else "结束识别")
        
        if not status: 
            self.reset_recognition_state()

    def reset_recognition_state(self):
        self.face_name = None
        self.voice_name = None
        self.getAudiotimes = 0 
        self.reset_labels()

    def toggle_recognize_realtime(self):
        if not self.recognizing:
            if self.registering:
                messagebox.showwarning("操作受限", "正在进行注册任务，请先完成或取消。")
                return
            if not self.faceboxes_net or not self.arcface_model or not self.voice_predictor:
                messagebox.showerror("模型错误", "所需模型未完全加载，无法开始实时识别。")
                return
            
            # self.stop_all_previews_and_recognitions() 
            self.update_queue.put((self.set_recognizing_status, (True, "实时识别"), {}))
            self.reset_recognition_state()
            self.verification_done = False 

            print("启动线程前："+str(self.recognizing))
            
            print("启动实时人脸识别线程...")
            self.face_recognition_thread = threading.Thread(target=recognize_real_face, args=(self, self.update_queue), daemon=True, name="RealtimeFaceRecThread")
            self.face_recognition_thread.start()

            print("启动实时声纹识别线程...")
            self.voice_recognition_thread = threading.Thread(target=recognize_real_voice, args=(self, self.update_queue), daemon=True, name="RealtimeVoiceRecThread")
            self.voice_recognition_thread.start()
        else:
            print("用户请求停止实时识别...")
            self.update_queue.put((self.set_recognizing_status, (False, "实时识别"), {}))
            self.stop_all_previews_and_recognitions() 

    def toggle_recognize_from_video(self):
        video_path = self.video_path_var.get()
        if not video_path:
            messagebox.showwarning("文件未选择", "请先选择一个视频文件。")
            return

        if not self.recognizing:
            if self.registering:
                messagebox.showwarning("操作受限", "正在进行注册任务，请先完成或取消。")
                return
            if not self.faceboxes_net or not self.arcface_model or not self.voice_predictor:
                messagebox.showerror("模型错误", "所需模型未完全加载，无法开始视频识别。")
                return
            
            self.update_queue.put((self.set_recognizing_status, (True, "开始识别"), {}))
            self.reset_recognition_state()
            self.verification_done = False

            print("启动线程前："+str(self.recognizing))
            
            print("启动视频人脸识别线程...")
            self.face_recognition_thread = threading.Thread(target=process_video_frames, args=(self, self.update_queue, video_path), daemon=True, name="VideoFaceRecThread")
            self.face_recognition_thread.start()

            print("启动视频声纹识别线程...")
            self.voice_recognition_thread = threading.Thread(target=process_video_audio, args=(self, self.update_queue, video_path), daemon=True, name="VideoVoiceRecThread")
            self.voice_recognition_thread.start()
        else:
            print("用户请求停止视频识别...")
            self.update_queue.put((self.set_recognizing_status, (False, "开始识别"), {}))
            self.stop_all_previews_and_recognitions()

    def initiate_registration(self):
        if self.recognizing or self.registering:
            messagebox.showwarning("操作受限", "正在进行识别或另一注册任务。")
            return
        self.stop_all_previews_and_recognitions()

        self.reg_selection_window = tk.Toplevel(self.root)
        self.reg_selection_window.title("选择注册方式")
        self.reg_selection_window.geometry("300x150")
        self.reg_selection_window.transient(self.root)
        self.reg_selection_window.grab_set()

        tk.Button(self.reg_selection_window, text="视频文件注册", command=lambda: self.handle_registration_choice("video")).pack(pady=5)
        tk.Button(self.reg_selection_window, text="实时输入注册", command=lambda: self.handle_registration_choice("realtime")).pack(pady=5)
        tk.Button(self.reg_selection_window, text="取消", command=self.reg_selection_window.destroy).pack(pady=10)

    def handle_registration_choice(self, choice):
        self.reg_selection_window.destroy()
        video_path = self.video_path_var.get()

        if choice == "video":
            if not video_path:
                messagebox.showwarning("文件未选择", "请先选择一个视频文件进行注册。")
                return
        
        name = simpledialog.askstring("注册名称", "请输入注册用户的名称:", parent=self.root)
        if not name or not name.strip():
            messagebox.showwarning("输入无效", "请输入有效的用户名称。")
            return
        name = name.strip()

        user_db_path_check = os.path.join(VOICE_RECOGNITION_AUDIO_DB, f"{name}.npy")
        user_folder_path = os.path.join(DATABASE_PATH, name)

        if os.path.exists(user_db_path_check) or os.path.isdir(user_folder_path):
            if not messagebox.askyesno("用户已存在", f"用户 '{name}' 的数据 (声纹或文件夹) 已存在。是否覆盖并继续注册？\n(人脸数据将追加，旧的同名人脸数据不会被删除)", parent=self.root): 
                return
        
        ensure_user_database_folder(name)

        if not self.faceboxes_net or not self.arcface_model or not self.voice_predictor:
            messagebox.showerror("模型错误", "所需模型未完全加载，无法开始注册。")
            return

        self.registering = True
        self.register_face_completed = False
        self.register_voice_completed = False
        self.reset_labels()
        self.realtime_rec_button.config(state=tk.DISABLED)
        self.video_rec_button.config(state=tk.DISABLED)

        if choice == "video":
            print(f"开始从视频为用户 '{name}' 进行注册...")
            self.voice_registration_thread = threading.Thread(target=register_audio_from_video, args=(self, self.update_queue, video_path, name), daemon=True, name="VideoAudioRegThread")
            self.face_registration_thread = threading.Thread(target=register_faces_from_video, args=(self, self.update_queue, video_path, name), daemon=True, name="VideoFaceRegThread")
        elif choice == "realtime":
            messagebox.showinfo("注册提示", "将首先进行5秒的声音注册，请正对麦克风清晰说话。然后会进行人脸注册，请正对摄像头。", parent=self.root)
            print(f"开始从实时输入为用户 '{name}' 进行注册...")
            self.voice_registration_thread = threading.Thread(target=register_audio_from_realtime, args=(self, self.update_queue, name), daemon=True, name="RealtimeAudioRegThread")
            self.face_registration_thread = threading.Thread(target=register_faces_from_realtime, args=(self, self.update_queue, name), daemon=True, name="RealtimeFaceRegThread")

        self.voice_registration_thread.start()
        self.face_registration_thread.start()

    def mark_audio_registered(self):
        self.register_voice_completed = True
        self.check_registration_complete()

    def mark_face_registered(self):
        self.register_face_completed = True
        self.check_registration_complete()
    
    def registration_error_occurred(self, is_face=False, is_audio=False):
        print(f"注册错误: 人脸={is_face}, 音频={is_audio}")
        self.registering = False 
        self.realtime_rec_button.config(state=tk.NORMAL)
        self.video_rec_button.config(state=tk.NORMAL)
        messagebox.showerror("注册失败", "注册过程中发生错误，请查看日志。", parent=self.root)
        self.reset_labels()
        self.register_face_completed = False
        self.register_voice_completed = False

    def check_registration_complete(self):
        if self.registering and self.register_face_completed and self.register_voice_completed:
            self.registering = False
            messagebox.showinfo("注册成功", "用户注册成功完成！", parent=self.root)
            self.reset_labels()
            self.realtime_rec_button.config(state=tk.NORMAL)
            self.video_rec_button.config(state=tk.NORMAL)
            self.register_face_completed = False
            self.register_voice_completed = False
    
    def show_db_empty_message(self):
        messagebox.showerror("数据库为空", "人脸和声纹数据库均为空，请先注册用户数据。", parent=self.root)
        self.reset_labels()
        if self.recognizing:
            self.update_queue.put((self.set_recognizing_status, (False, "实时识别"), {}))
            self.update_queue.put((self.set_recognizing_status, (False, "开始识别"), {}))

    def manage_users_window(self):
        if self.recognizing or self.registering:
            messagebox.showwarning("操作受限", "正在进行识别或注册任务，请先停止。")
            return

        self.manage_win = tk.Toplevel(self.root)
        self.manage_win.title("用户管理")
        self.manage_win.geometry("300x350")
        self.manage_win.transient(self.root)
        self.manage_win.grab_set()

        tk.Label(self.manage_win, text="选中用户后点击删除按钮", fg="#555").pack(pady=5)
        
        list_frame = tk.Frame(self.manage_win)
        list_frame.pack(pady=5, fill=tk.BOTH, expand=True)
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.user_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, selectmode=tk.SINGLE, exportselection=False)
        self.user_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.user_listbox.yview)

        load_users_to_listbox(self.user_listbox)

        tk.Button(self.manage_win, text="删除选中用户", command=self.confirm_delete_user, bg="#FF4C4C", fg="white").pack(pady=10)

    def confirm_delete_user(self):
        selected_indices = self.user_listbox.curselection()
        if not selected_indices:
            messagebox.showwarning("未选择用户", "请先在列表中选择一个用户进行删除。", parent=self.manage_win)
            return
        username_to_delete = self.user_listbox.get(selected_indices[0])

        if messagebox.askyesno("确认删除", f"确定要永久删除用户 '{username_to_delete}' 的所有数据吗？此操作无法撤销。", icon='warning', parent=self.manage_win):
            if not self.voice_predictor:
                messagebox.showerror("模型错误", "声纹识别模型未加载，无法完成删除操作。", parent=self.manage_win)
                return

            success, message = delete_user(username_to_delete, self.voice_predictor)
            if success:
                messagebox.showinfo("删除成功", message, parent=self.manage_win)
            else:
                messagebox.showerror("删除失败", message, parent=self.manage_win)
            
            load_users_to_listbox(self.user_listbox) 
            # Use update_queue for main thread label updates if preferred, or direct if simple enough
            self.update_info_on_main_thread(f"'{username_to_delete}' 删除操作: {('成功' if success else '失败')}", "green" if success else "red")


    def update_info_on_main_thread(self, text, color='black', label_widget=None):
        if label_widget is None:
            label_widget = self.result_label # 默认为人脸识别结果标签
        
        prefix_map = {self.result_label: "人脸识别结果: ", self.voice_label: "语音识别结果: "}
        prefix = prefix_map.get(label_widget, "状态: ") # 默认前缀
        label_widget.config(text=f"{prefix}{text}", fg=color)

    def update_result_label(self, text, prefix="人脸识别结果: ", fg='black'):
        self.result_label.config(text=f'{prefix}{text}', fg=fg)

    def update_voice_label(self, text, prefix="语音识别结果: ", fg='black'):
        self.voice_label.config(text=f'{prefix}{text}', fg=fg)

    def reset_labels(self):
        self.update_result_label("--")
        self.update_voice_label("--")

    def verify_success(self):
        if self.verification_success_light_open or self.verification_done:
            return
        self.verification_done = True
        self.verification_success_light_open = True
        print("核验通过，亮绿灯...")
        lighting('green') 
        self.root.after(4000, self.on_success_light_close) # 增加延迟以观察灯效

    def on_success_light_close(self):
        print("绿灯关闭。")
        self.verification_success_light_open = False
        self.verification_done = False 
        self.reset_labels() 

    def verify_timeout(self):
        if self.verification_timeout_light_open or self.verification_done:
            return
        self.verification_done = True
        self.verification_timeout_light_open = True
        print("核验超时或失败，亮红灯...")
        lighting('red')
        self.root.after(4000, self.on_timeout_light_close) # 增加延迟

    def on_timeout_light_close(self):
        print("红灯关闭。")
        self.verification_timeout_light_open = False
        self.verification_done = False
        self.reset_labels()

    def show_message(self, title, message): 
        messagebox.showinfo(title, message, parent=self.root)

    def on_closing(self):
        print("正在关闭应用程序...")
        self.stop_all_previews_and_recognitions()
        if pygame:
            pygame.mixer.quit()
            pygame.quit()
        self.root.destroy()

if __name__ == "__main__":
    print("使用系统默认摄像头和麦克风启动。")

    root = tk.Tk()
    app = BioAccessSystemGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop() 