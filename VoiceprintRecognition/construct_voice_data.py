from mvector.predict import MVectorPredictor
import soundfile,moviepy
import torch
import torchaudio
import os
from moviepy import AudioFileClip


if __name__ == "__main__":
    predictor = MVectorPredictor(configs='configs/tdnn.yml',audio_db_path='audio_test_db',
                                 model_path='models/TDNN_big/best_model')

    register_path = 'video_db'#存放要注册到声纹库的数据
    for root, dirs, files in os.walk(register_path):
        for dir in dirs:#文件夹名为身份信息
            dir_path = os.path.join(register_path, dir)
            for file in os.listdir(dir_path):
                register_file_path = os.path.join(dir_path, file)
                # 注册用户音频,audio_data支持文件路径，文件对象，字节，numpy
                predictor.register(user_name=dir, audio_data=register_file_path)


