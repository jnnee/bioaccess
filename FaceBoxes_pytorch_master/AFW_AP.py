import numpy as np
from scipy.io import loadmat
from sklearn.metrics import average_precision_score
# 1.从 .txt 文件加载数据集标注
def load_ground_truths_from_txt(file_path):
    """
    从 .txt 文件中加载 ground_truths。
    :param file_path: .txt 文件路径
    :return: ground_truths = [(image_id, x1, y1, x2, y2), ...]
    """
    ground_truths = []

    with open(file_path, 'r') as f:
        for line in f:
            parts = line.strip().split()
            image_id = parts[0]
            x1, y1, x2, y2 = int(parts[1]), int(parts[2]), int(parts[3]), int(parts[4])
            ground_truths.append((image_id, x1, y1, x2, y2))

    return ground_truths
# 2. 加载检测结果并转换为 detections 格式
def load_detections(detection_file):
    """
    从检测结果文件中加载数据并转换为 detections 格式。
    :param detection_file: 检测结果文件路径
    :return: detections = [(image_id, confidence, x1, y1, x2, y2, class_id), ...]
    """
    detections = []

    with open(detection_file, 'r') as f:
        for line in f:
            parts = line.strip().split()
            image_id = parts[0]
            confidence = float(parts[1])
            x1, y1, x2, y2 = float(parts[2]), float(parts[3]), float(parts[4]), float(parts[5])
            detections.append((image_id, confidence, x1, y1, x2, y2))

    return detections

# 3. 计算 IoU（Intersection over Union）
def calculate_iou(box1, box2):
    """
    计算两个框的 IoU。
    :param box1: [x1, y1, x2, y2]
    :param box2: [x1, y1, x2, y2]
    :return: IoU
    """
    # 计算交集区域
    x1 = max(box1[0], box2[0])
    y1 = max(box1[1], box2[1])
    x2 = min(box1[2], box2[2])
    y2 = min(box1[3], box2[3])
    inter_area = max(0, x2 - x1) * max(0, y2 - y1)

    # 计算并集区域
    box1_area = (box1[2] - box1[0]) * (box1[3] - box1[1])
    box2_area = (box2[2] - box2[0]) * (box2[3] - box2[1])
    union_area = box1_area + box2_area - inter_area

    return inter_area / union_area if union_area > 0 else 0

def calculate_ap(ground_truths, detections, iou_threshold=0.5):
    """
    计算 AP。
    :param ground_truths: 标注数据 [(image_id, x1, y1, x2, y2), ...]
    :param detections: 检测结果 [(image_id, confidence, x1, y1, x2, y2), ...]
    :param iou_threshold: IoU 阈值
    :return: AP 值
    """
    # 按置信度排序
    detections = sorted(detections, key=lambda x: x[1], reverse=True)

    # 初始化变量
    tp = np.zeros(len(detections))  # True Positives
    fp = np.zeros(len(detections))  # False Positives
    matched_gt = set()  # 已匹配的标注框

    # 遍历检测结果
    for i, detection in enumerate(detections):
        image_id, confidence, x1, y1, x2, y2 = detection
        max_iou = 0
        best_gt = None

        # 遍历标注框，找到最佳匹配
        for gt in ground_truths:
            if gt[0] == image_id:  # 检查是否为同一张图片
                iou = calculate_iou([x1, y1, x2, y2], [gt[1], gt[2], gt[3], gt[4]])
                if iou > max_iou:
                    max_iou = iou
                    best_gt = gt

        # 判断是否为 TP 或 FP
        if max_iou > iou_threshold and best_gt not in matched_gt:
            tp[i] = 1  # True Positive
            matched_gt.add(best_gt)  # 标记为已匹配
        else:
            fp[i] = 1  # False Positive

    # 计算累积的 TP 和 FP
    tp_cumsum = np.cumsum(tp)
    fp_cumsum = np.cumsum(fp)

    # 计算 Precision 和 Recall
    precision = tp_cumsum / (tp_cumsum + fp_cumsum)
    recall = tp_cumsum / len(ground_truths)

    # 计算 AP（使用 11-point interpolation）
    ap = 0
    for t in np.arange(0, 1.1, 0.1):
        if np.sum(recall >= t) == 0:
            p = 0
        else:
            p = np.max(precision[recall >= t])
        ap += p / 11

    return ap,max(tp),max(fp), max(recall)

# 5. 主函数
def main():
    # 加载标注数据
    ground_truths = load_ground_truths_from_txt('data/AFW/ground_truths.txt')

    # 加载检测结果
    detections = load_detections('eval/AFW_dets.txt')  # 替换为你的检测结果文件路径

    # 计算 AP
    ap,tp_cumsum,fp_cumsum, recall = calculate_ap(ground_truths, detections)
    print(f" 累积真阳性数: {tp_cumsum},累积负阳性数: {fp_cumsum}， 召回率: {recall:.4f}，平均精度: {ap:.4f}")

if __name__ == '__main__':
    main()