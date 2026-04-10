import os
import cv2
import torch
import numpy as np
import sys
from pathlib import Path
current_dir = Path(__file__).resolve().parent
sys.path.append(str(current_dir))
current_dir = Path(__file__).resolve().parent.resolve().parent
sys.path.append(str(current_dir))

from FaceBoxes_pytorch_master.models.faceboxes import FaceBoxes
import matplotlib.pyplot as plt
from FaceBoxes_pytorch_master.utils.box_utils import decode
from FaceBoxes_pytorch_master.utils.nms_wrapper import nms
from FaceBoxes_pytorch_master.utils.timer import Timer
from FaceBoxes_pytorch_master.data.config import cfg
from FaceBoxes_pytorch_master.layers.functions.prior_box import PriorBox

def check_keys(model, pretrained_state_dict):
    ckpt_keys = set(pretrained_state_dict.keys())
    model_keys = set(model.state_dict().keys())
    used_pretrained_keys = model_keys & ckpt_keys
    unused_pretrained_keys = ckpt_keys - model_keys
    missing_keys = model_keys - ckpt_keys
    print('Missing keys:{}'.format(len(missing_keys)))
    print('Unused checkpoint keys:{}'.format(len(unused_pretrained_keys)))
    print('Used keys:{}'.format(len(used_pretrained_keys)))
    assert len(used_pretrained_keys) > 0, 'load NONE from pretrained checkpoint'
    return True


def remove_prefix(state_dict, prefix):
    ''' Old style model is stored with all names of parameters sharing common prefix 'module.' '''
    print('remove prefix \'{}\''.format(prefix))
    f = lambda x: x.split(prefix, 1)[-1] if x.startswith(prefix) else x
    return {f(key): value for key, value in state_dict.items()}
def load_model(model, pretrained_path, load_to_cpu):
    print('Loading pretrained model from {}'.format(pretrained_path))
    if load_to_cpu:
        pretrained_dict = torch.load(pretrained_path, map_location=lambda storage, loc: storage)
    else:
        device = torch.cuda.current_device()
        pretrained_dict = torch.load(pretrained_path, map_location=lambda storage, loc: storage.cuda(device))
    if "state_dict" in pretrained_dict.keys():
        pretrained_dict = remove_prefix(pretrained_dict['state_dict'], 'module.')
    else:
        pretrained_dict = remove_prefix(pretrained_dict, 'module.')
    check_keys(model, pretrained_dict)
    model.load_state_dict(pretrained_dict, strict=False)
    return model
def predict(image_path, model, device, save_folder, confidence_threshold=0.7, vis_thres=0.6):
    """
    使用训练好的模型检测图像中的人脸，并裁剪保存检测到的人脸。

    Args:
        image_path (str): 输入图像的路径。
        model (torch.nn.Module): 训练好的FaceBoxes模型。
        device (torch.device): 使用的设备（CPU或CUDA）。
        save_folder (str): 保存裁剪人脸的文件夹路径。
        confidence_threshold (float): 置信度阈值，低于该阈值的检测框将被忽略。
        vis_thres (float): 可视化阈值，低于该阈值的检测框将不会被绘制。
    """
    # 确保保存文件夹存在
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)

    # 读取图像
    img_raw = cv2.imread(image_path, cv2.IMREAD_COLOR)
    img = np.float32(img_raw)

    # 图像预处理
    im_height, im_width, _ = img.shape
    scale = torch.Tensor([img.shape[1], img.shape[0], img.shape[1], img.shape[0]])
    img -= (104, 117, 123)
    img = img.transpose(2, 0, 1)
    img = torch.from_numpy(img).unsqueeze(0)
    img = img.to(device)
    scale = scale.to(device)

    # 前向传播
    loc, conf = model(img)
    priorbox = PriorBox(cfg, image_size=(im_height, im_width))
    priors = priorbox.forward()
    priors = priors.to(device)
    prior_data = priors.data
    boxes = decode(loc.data.squeeze(0), prior_data, cfg['variance'])
    boxes = boxes * scale
    boxes = boxes.cpu().numpy()
    scores = conf.squeeze(0).data.cpu().numpy()[:, 1]

    # 忽略低置信度的检测框
    inds = np.where(scores > confidence_threshold)[0]
    boxes = boxes[inds]
    scores = scores[inds]

    # 对检测框进行排序并应用NMS
    order = scores.argsort()[::-1]
    boxes = boxes[order]
    scores = scores[order]
    dets = np.hstack((boxes, scores[:, np.newaxis])).astype(np.float32, copy=False)
    keep = nms(dets, 0.3, force_cpu=True)
    dets = dets[keep, :]

    # 裁剪并保存检测到的人脸
    for i, b in enumerate(dets):
        if b[4] < vis_thres:
            continue
        xmin, ymin, xmax, ymax = map(int, b[:4])
        face = img_raw[ymin:ymax, xmin:xmax]
        face_path = os.path.join(save_folder, f'face_{i}.jpg')
        cv2.imwrite(face_path, face)
        print(f'Saved face to {face_path}')

    # 可视化检测结果
    for b in dets:
        if b[4] < vis_thres:
            continue
        xmin, ymin, xmax, ymax = map(int, b[:4])
        cv2.rectangle(img_raw, (xmin, ymin), (xmax, ymax), (0, 0, 255), 2)
        cv2.putText(img_raw, f'{b[4]:.2f}', (xmin, ymin - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    # 显示结果
    plt.imshow(cv2.cvtColor(img_raw, cv2.COLOR_BGR2RGB))
    plt.show()
def predict_num(pil_image, model, device, confidence_threshold=0.7, vis_thres=0.6):
    """
    使用训练好的模型检测 PIL 图像中的人脸，并裁剪保存检测到的人脸。

    Args:
        pil_image (PIL.Image): 输入的 PIL 图像。
        model (torch.nn.Module): 训练好的 FaceBoxes 模型。
        device (torch.device): 使用的设备（CPU 或 CUDA）。
        confidence_threshold (float): 置信度阈值，低于该阈值的检测框将被忽略。
        vis_thres (float): 可视化阈值，低于该阈值的检测框将不会被绘制。

    Returns:
        List[np.ndarray]: 裁剪后的人脸图像列表。
    """
    # 将 PIL 图像转换为 OpenCV 格式（BGR）
    img_raw = np.array(pil_image)  # PIL 转 NumPy 数组 (RGB)
    img_raw = cv2.cvtColor(img_raw, cv2.COLOR_RGB2BGR)  # RGB 转 BGR

    # 图像预处理
    img = np.float32(img_raw)
    im_height, im_width, _ = img.shape
    scale = torch.Tensor([img.shape[1], img.shape[0], img.shape[1], img.shape[0]])
    img -= (104, 117, 123)
    img = img.transpose(2, 0, 1)
    img = torch.from_numpy(img).unsqueeze(0)
    img = img.to(device)
    scale = scale.to(device)

    # 前向传播
    loc, conf = model(img)
    priorbox = PriorBox(cfg, image_size=(im_height, im_width))
    priors = priorbox.forward()
    priors = priors.to(device)
    prior_data = priors.data
    boxes = decode(loc.data.squeeze(0), prior_data, cfg['variance'])
    boxes = boxes * scale
    boxes = boxes.cpu().numpy()
    scores = conf.squeeze(0).data.cpu().numpy()[:, 1]

    # 忽略低置信度的检测框
    inds = np.where(scores > confidence_threshold)[0]
    boxes = boxes[inds]
    scores = scores[inds]

    # 对检测框进行排序并应用 NMS
    order = scores.argsort()[::-1]
    boxes = boxes[order]
    scores = scores[order]
    dets = np.hstack((boxes, scores[:, np.newaxis])).astype(np.float32, copy=False)
    keep = nms(dets, 0.3, force_cpu=True)
    dets = dets[keep, :]

    # 裁剪并保存检测到的人脸
    faces = []
    for i, b in enumerate(dets):
        if b[4] < vis_thres:
            continue
        # 确保坐标不越界
        xmin = max(int(b[0]), 1)
        ymin = max(int(b[1]), 1)
        xmax = min(int(b[2]), im_width)
        ymax = min(int(b[3]), im_height)
        # 检查边界条件，避免无效区域
        if xmax > xmin and ymax > ymin:
            face = img_raw[ymin:ymax, xmin:xmax]
            faces.append(face)
        else:
            print(f"忽略无效人脸边界框: ({xmin}, {ymin}, {xmax}, {ymax})")

    return faces
if __name__ == '__main__':
    # 加载模型
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    net = FaceBoxes(phase='test', size=None, num_classes=2)
    net = load_model(net, 'weights/FaceBoxes.pth', False)
    net.eval()
    net = net.to(device)

    # 预测并裁剪人脸
    image_path = 'crowd.jpg'  # 替换为你的图像路径
    save_folder = 'output_faces'  # 替换为你想保存裁剪人脸的文件夹路径
    predict(image_path, net, device, save_folder)