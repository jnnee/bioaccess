import sys
import os

# 获取当前脚本的绝对路径
current_dir = os.path.dirname(os.path.abspath(__file__))
# 获取项目根目录
project_root = os.path.abspath(os.path.join(current_dir, '..'))
# 将项目根目录添加到 sys.path
sys.path.insert(0, project_root)

from PIL import Image

from arcface import Arcface

# 按钮调用此方法能够将人脸数据转换成特征数据库
def construct_face_data(face_path= 'face_img', dataset_path = 'face_embedding_data/user.txt'):
    model = Arcface()

    model.construct_dataset(face_path, dataset_path)

if __name__ == "__main__":
    # 这部分代码只会在直接运行此脚本时执行
    construct_face_data(face_path= 'face_img', dataset_path = 'face_embedding_data/test.txt')





