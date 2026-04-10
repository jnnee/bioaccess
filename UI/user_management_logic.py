'''User management logic'''
import os
import shutil
import json # For potentially reading/writing user data if stored in JSON format elsewhere
import sys
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)
# Import from project modules
from config import DATABASE_PATH, FACE_EMBEDDING_USER_TXT
from utils import load_user_embeddings, save_user_embeddings # ADDED: Import new utility functions

# Global voice predictor (to be set by main_app if needed for user deletion)
# voice_predictor_manage = None

# def set_management_models(predictor_voice):
#     global voice_predictor_manage
#     voice_predictor_manage = predictor_voice

def load_users_to_listbox(user_listbox_widget):
    """Loads user data into the provided listbox widget."""
    user_listbox_widget.delete(0, 'end')  # tk.END is not defined here, use 'end' string
    try:
        if not os.path.isdir(DATABASE_PATH):
            # Handle this by showing a message in the listbox, or raising an error to be caught by UI
            user_listbox_widget.insert('end', f"数据库路径 {DATABASE_PATH} 不存在")
            print(f"错误: 数据库路径 {DATABASE_PATH} 不是一个目录。")
            return False # Indicate failure

        users_found = False
        for entry in os.scandir(DATABASE_PATH):
            if entry.is_dir():
                # Exclude common non-user folders
                if entry.name.startswith('.') or entry.name == "__pycache__":
                    continue
                username = entry.name
                user_listbox_widget.insert('end', username)
                users_found = True
        
        if not users_found:
            user_listbox_widget.insert('end', "数据库中无用户数据")
        return True # Indicate success or partial success

    except FileNotFoundError:
        user_listbox_widget.insert('end', f"指定的文件夹 {DATABASE_PATH} 不存在")
        print(f"错误: 指定的文件夹 {DATABASE_PATH} 未找到。")
        return False
    except NotADirectoryError as e:
        user_listbox_widget.insert('end', str(e))
        print(f"错误: {e}")
        return False
    except Exception as e:
        user_listbox_widget.insert('end', f"加载数据库时出错: {e}")
        print(f"加载数据库时出错: {e}")
        return False

def delete_user(username, voice_predictor_instance): # voice_predictor_instance is MVectorPredictor
    """Deletes a user's data from all relevant locations."""
    if not username:
        print("错误: 未提供用于删除的用户名。")
        return False, "未提供用户名"

    all_deleted_successfully = True
    messages = []

    # 1. Delete from voice database (VoiceprintRecognition/audio_db)
    if voice_predictor_instance:
        try:
            # remove_user should return True on success, False or raise error on failure
            # Based on original code, it seems to return True/False
            voice_delete_success = voice_predictor_instance.remove_user(username)
            if voice_delete_success:
                msg = f"成功删除用户 '{username}' 的声纹数据。"
                print(msg)
                messages.append(msg)
            else:
                # This case might mean user not found in voice DB or other error
                msg = f"用户 '{username}' 在声纹数据库中未找到或删除失败。"
                print(msg)
                messages.append(msg)
                # Don't set all_deleted_successfully to False if user simply not found
        except Exception as e:
            msg = f"删除用户 '{username}' 的声纹数据时出错: {e}"
            print(msg)
            messages.append(msg)
            all_deleted_successfully = False # Error occurred
    else:
        msg = "语音识别模型未初始化，无法删除声纹数据。"
        print(msg)
        messages.append(msg)
        all_deleted_successfully = False # Critical component missing

    # 2. Delete from face database (arcface_pytorch_main/face_embedding_data/user.txt)
    try:
        if os.path.exists(FACE_EMBEDDING_USER_TXT):
            all_user_embeddings = load_user_embeddings(FACE_EMBEDDING_USER_TXT)
            if username in all_user_embeddings:
                del all_user_embeddings[username]
                save_user_embeddings(FACE_EMBEDDING_USER_TXT, all_user_embeddings)
                msg = f"成功从 {FACE_EMBEDDING_USER_TXT} 删除用户 '{username}' 的人脸数据。"
                print(msg)
                messages.append(msg)
            else:
                msg = f"在 {FACE_EMBEDDING_USER_TXT} 中未找到用户 '{username}' 的人脸数据。"
                print(msg)
                messages.append(msg)
        else:
            msg = f"人脸特征文件 {FACE_EMBEDDING_USER_TXT} 不存在。"
            print(msg)
            messages.append(msg)
            # This might not make all_deleted_successfully False if other parts succeed
            # and the goal is to remove user where they exist.

    except Exception as e:
        msg = f"删除用户 '{username}' 的人脸数据 ({FACE_EMBEDDING_USER_TXT}) 时出错: {e}"
        print(msg)
        messages.append(msg)
        all_deleted_successfully = False

    # 3. Delete from general database (./database/<username> folder)
    user_data_folder = os.path.join(DATABASE_PATH, username)
    try:
        if os.path.exists(user_data_folder):
            if os.path.isdir(user_data_folder):
                shutil.rmtree(user_data_folder)
                msg = f"成功删除用户 '{username}' 的数据文件夹: {user_data_folder}"
                print(msg)
                messages.append(msg)
            else:
                # This case should ideally not happen if DATABASE_PATH structure is consistent
                os.remove(user_data_folder) # If it's a file for some reason
                msg = f"已删除文件形式的用户数据 '{username}' 于: {user_data_folder}"
                print(msg)
                messages.append(msg)
        else:
            msg = f"用户 '{username}' 的数据文件夹 {user_data_folder} 不存在。"
            print(msg)
            messages.append(msg)

    except Exception as e:
        msg = f"删除用户 '{username}' 的数据文件夹 ({user_data_folder}) 时出错: {e}"
        print(msg)
        messages.append(msg)
        all_deleted_successfully = False

    final_message = "\n".join(messages)
    if not messages: # Should not happen if logic is correct
        final_message = f"处理用户 '{username}' 删除操作完成，但无具体状态信息。"

    return all_deleted_successfully, final_message 