import numpy as np
from PIL.Image import Image
import  ast
from .arcface import Arcface
def read_from_txt(filename):
    labels = []
    emb = []

    with open(filename, "r", encoding="utf-8") as f:
        lines = f.readlines()

    for line in lines:
        label, image_path = line.strip().split(": ")
        labels.append(label)
        emb.append(image_path)

    return labels, emb


def recognize_face(unrecongnized_face_path = None , unrecongnized_face = None,dataset_path  = None,model = None,threshould=0.958):
    '''
    本方法用于识别人脸 返回人脸名称
    unrecongnized_face_path: 待识别人脸的路径
    unrecongnized_face: 待识别的人脸
    dataset_path: 人脸数据库路径
    '''
    if unrecongnized_face_path is not None:
        # 获取待识别图像的embedding
        unrecong_emb = model.get_embedding(image_path=unrecongnized_face_path, image=None)
    elif unrecongnized_face is not None:
        unrecong_emb = model.get_embedding(image=unrecongnized_face, image_path=None)

    labels, emb = read_from_txt(dataset_path)

    emb_np = []  # 将字符串转化为numpy数组
    dist = []
    
    for eb in emb:
        emb_np.append(np.array(ast.literal_eval(eb)))
        dist.append(np.linalg.norm(np.array(ast.literal_eval(eb)) - unrecong_emb, axis=1))
        # print(dist)
    if len(dist)==0:
        return 0
    min_dist=min(dist)
    print("人脸距离：", min_dist)
    if min_dist<threshould:
        return labels[dist.index(min(dist))]
    else:
        return '未识别到用户'

