# 生物特征认证门禁系统

## 目录
- [系统简介](#系统简介)
- [环境配置](#环境配置)
- [模型训练与测试](#模型训练与测试)
  - [人脸检测模型(FaceBoxes)](#人脸检测模型faceboxes)
  - [人脸识别模型(ArcFace)](#人脸识别模型arcface)
  - [声纹识别模型(TDNN)](#声纹识别模型tdnn)
- [系统部署](#系统部署)
- [项目结构](#项目结构)


---

## 系统简介
本系统是基于多模态生物特征识别的智能门禁解决方案，整合了以下核心技术：
- **人脸检测**：采用轻量化FaceBoxes模型实现实时人脸定位
- **人脸识别**：基于ArcFace模型实现高精度身份认证
- **声纹识别**：利用TDNN网络进行说话人验证
- **多模态融合**：双重生物特征交叉验证提升安全性

![系统界面](assets/system_interface.png)

---

## 环境配置

### 硬件要求
- Jetson Orin Nano开发板
- RTSP协议网络摄像头
- 6麦克风阵列
- 多色状态指示灯

### 软件依赖
```bash
# 安装项目依赖
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple/

# 特殊依赖处理
sudo apt-get install python3-matplotlib
pip install h5py-3.8.0-cp310-cp310-manylinux_2_17_aarch64.manylinux2014_aarch64.whl

# MMCV编译安装
cd mmcv-main
pip install -r requirements/optional.txt
pip uninstall ninja
pip install -e . -v
```
---
## 模型训练与测试
### 人脸检测模型(FaceBoxes)
训练流程如下
#### 编译NMS模块
```bash
cd FaceBoxes_pytorch_master/utils
python build.py build_ext --inplace
```
#### 启动训练（需要进入到train.py目录）
```bash
# 退回上一目录，执行训练文件
cd ..
python train.py
```
#### 测试验证
```bash
python test.py
python AFW_AP.py  # 计算AP指标


# 使用图片进行测试
python predict.py
```

### 人脸识别模型(ArcFace)
#### 训练配置内容
```bash
#configs/arcface.yml
backbone: "iresnet50"
input_shape: [112, 112]
train_list: "data/cls_train.txt"
```
#### 启动训练
```bash
# 进入到目录：arcface_pytorch_main
cd bio_Access/arcface_pytorch_main
python train.py
```
### 性能评估
```bash
python eval_LFW.py  # LFW测试集验证
# 图片测试
python predict.py
```

### 声纹识别模型(TDNN)
#### 创建数据

```bash
# 进入到指定目录
cd bioAccess/VoiceprintRecognition
# 运行此文件得到数据列表文件
python create_data.py
```
#### 特征提取
```bash
# 完成数据列表的获取后，提取音频特征以加快数据处理
python extract_features.py --config configs/tdnn.yml
```
#### 模型训练
修改VoiceprintRecognition/configs/tdnn.yml配置文件
 
将`dataset_conf.train_list`、`dataset_conf.enroll_list`和`dataset_conf.trials_list`对应修改为

`train_list_features.txt`、`enroll_list_features.txt`和`trials_list_features.txt`

此处请参照指导书所示。

随后执行如下训练代码：

```bash
CUDA_VISIBLE_DEVICES=0 python train.py
```
#### 实时测试
```bash
# 在bioAccess/VoiceprintRecognition目录下运行
python eval.py
```
---
## 系统部署
### 硬件配置
```bash
# RTSP摄像头网络设置，根据自己实际的摄像头ip地址在show_config.py里面修改
rtsp_url = 'rtsp://admin:123456@192.168.1.103/streaming/Channels/103'
```
### 麦克风阵列测试
```bash
python test_mic1.py  # 主麦选择测试
```

### 灯光测试
```bash
python light.py  # 主麦选择测试
```

### 系统启动
```bash
python main_app.py  # 启动图形界面
```
### 功能操作
| 功能     | 操作流程                                          |
|--------|-----------------------------------------------|
| 视频文件注册 | 上传视频文件 → 点击注册按钮 → 输入姓名 → 提取人脸特征和音频特征 → 保存至数据库 |
| 视频识别   | 上传视频文件 → 点击开始识别 → 得到识别结果                      |
| 实时识别   | 开启摄像头/麦克风 → 点击实时识别 → 双重生物验证                   |
| 用户管理   | 查看注册用户 → 删除异常条目                               |
---
## 项目结构
```
bioAccess/
├── FaceBoxes_pytorch_master/           # 人脸检测模型相关代码
│   ├── data/                           # 数据集
│   ├── models/                         # 模型定义
│   ├── utils/                          # 工具函数
│   ├── train.py                        # 训练脚本
│   ├── test.py                         # 测试脚本
│   └── predict.py                      # 预测脚本
├── arcface_pytorch_main/               # 人脸识别模型相关代码
│   ├── data/                           # 数据集
│   ├── nets/                           # 模型定义
│   ├── train.py                        # 训练脚本
│   └── predict.py                      # 预测脚本
├── VoiceprintRecognition/              # 声纹识别模型相关代码
│   ├── configs/                        # 配置文件
│   ├── data_utils/                     # 数据预处理工具
│   ├── models/                         # 模型定义
│   ├── train.py                        # 训练脚本
│   └── eval.py                         # 评估脚本
├── main_app.py                         # 系统主应用及GUI界面
├── UI/                                 # UI及核心逻辑相关模块
│   ├── config.py                       # 系统配置文件 (路径、模型参数等)
│   ├── utils.py                        # 通用工具函数
│   ├── media_processing.py             # 媒体处理逻辑 (视频/音频帧获取、播放等)
│   ├── recognition_logic.py            # 识别逻辑 (人脸和声纹识别核心功能)
│   ├── registration_logic.py           # 注册逻辑 (用户人脸和声纹数据采集与处理)
│   ├── user_management_logic.py        # 用户管理逻辑 (加载、删除用户等)
├── test_mic1.py                        # 老版麦克风测试代码
├── light.py                            # 灯光测试代码
├── requirements.txt                    # 项目依赖包
├── packet/                             # 本地提供的依赖包
```

