# BioAccess | 多模态生物特征认证门禁系统

## 目录
- [架构概览](#架构概览)
- [快速启动](#快速启动)
- [组件与配置说明](#组件与配置说明)
- [系统连接测试与排障](#系统连接测试与排障)
- [其他可选运行方式(本地实验)](#其他可选运行方式本地实验)
- [模型训练与测试(研发)](#模型训练与测试研发)
- [项目结构](#项目结构)

---

## 架构概览
本系统是基于多模态生物特征识别的智能门禁解决方案。当前系统采用**双服务架构**设计：
- **业务后端 ([backend-java](./backend-java/README.md))**：由 Java (Spring Boot) 编写，负责系统业务流编排、REST API 暴露、用户管理、以及 MySQL 数据持久化。所有的前台交互均默认对接此端点。
- **算法推理服务 ([inference-python](./inference-python/README.md))**：由 Python (FastAPI) 编写，不涉及业务逻辑，仅专注于向后端提供 AI 模型特征提取与比对（人脸 ArcFace，声纹 TDNN 等）。

---

## 快速启动
### 前提条件
- **Java 17+**、**Python 3.10+**、**MySQL 8+**

### 启动步骤 (5分钟极速上手)
**Step 1: 准备数据库 (MySQL)**
\\\sql
CREATE DATABASE IF NOT EXISTS bioaccess;
CREATE USER 'bioaccess'@'localhost' IDENTIFIED BY 'bioaccess';
GRANT ALL ON bioaccess.* TO 'bioaccess'@'localhost';
\\\

**Step 2: 启动 Python 推理服务 (终端窗口 1)**
\\\ash
cd inference-python
# 必须设置项目根目录，以便读取所需 AI 模型及依赖目录
set BIOACCESS_ROOT=d:\app\IdeaProjects\bioAccess
pip install -r requirements.txt -r requirements-ml.txt
uvicorn app.main:app --host 0.0.0.0 --port 8000
\\\

**Step 3: 启动 Java 后端服务 (终端窗口 2)**
\\\ash
cd backend-java
mvn spring-boot:run
\\\

**Step 4: 访问与使用**
服务全部启动后，浏览器访问基于后端的全流程页面。

---

## 组件与配置说明
| 组件 | 核心技术栈 | 默认端口 | 核心配置入口 |
|------|------------|----------|-------------|
| **Java 后端** | Spring Boot 3.2, MySQL | 8080 | [application.yml](backend-java/src/main/resources/application.yml) |
| **Python 推理** | FastAPI, PyTorch | 8000 | 环境变量 \BIOACCESS_ROOT\ |

🔔 **关键配置项提示**：
1. Java 侧的 \inference.base-url\ 默认指向 \http://localhost:8000\ (Python推理服务地址)，若 Python 服务更换 IP 需要同步更新此处。
2. Java 侧的阈值配置 \ioaccess.threshold.face-min-cosine\ 和 \oice-min-cosine\ 用于界定成功识别的边界。

---

## 系统连接测试与排障
- **检查推理服务连接**：访问 \http://localhost:8000/health\，应返回 200 及可用路径信息。
- **检查数据库联通**：Java 启动时无 \Connection refused\ 及正确的建表语句输出。

---

## 其他可选运行方式 (本地实验)
> 系统保留了早期基于本地硬件直连的启动脚本与 UI 界面模块。若需进行特定的硬件调试、直调验证等，**可作为可选运行方式**按以下指引操作。

### 可选功能操作流程与要求
- 需备有 Jetson Orin Nano / 本地 PC、RTSP 摄像头或 6 麦克风阵列。
- （如使用 RTSP 需修改对应配置源）

### 本地脚本启动
\\\ash
# 启动不再依赖 Java 的纯本地化历史 GUI 界面
python main_app.py

# 硬件控制与音频单元测试
python test_mic1.py
python light.py
\\\

---

## 模型训练与测试 (研发)
> 日常应用开发与部署可跳过此内容，以下内容主要面向算法微调人员。

### 人脸检测模型 (FaceBoxes)
\\\ash
cd FaceBoxes_pytorch_master/utils
python build.py build_ext --inplace
cd ..
python train.py
\\\

### 人脸识别模型 (ArcFace)
\\\ash
cd arcface_pytorch_main
# 参考修改 configs/arcface.yml
python train.py
\\\

### 声纹识别模型 (TDNN)
\\\ash
cd VoiceprintRecognition
python create_data.py
python extract_features.py --config configs/tdnn.yml
CUDA_VISIBLE_DEVICES=0 python train.py
\\\

---

## 项目结构
\\\	ext
bioAccess/
├── backend-java/                 # 后端应用模块：负责业务接口与 MySQL 数据流向 (Java)
├── inference-python/             # 算法推理模块：仅含模型推理与计算隔离 (Python)
├── docs/                         # 相关部署手册与说明支持
├── FaceBoxes_pytorch_master/     # [模型库] 人脸定位框体模型训练与支持
├── arcface_pytorch_main/         # [模型库] 人脸特征认证网络模型与支持
├── VoiceprintRecognition/        # [模型库] 声纹音频特征模型训练与支持
├── UI/                           # [可选运行] 先前保留原生桌面端界面的视图与逻辑
├── main_app.py                   # [可选运行] 先前保留原生桌面端界面主入口
└── test_mic1.py / light.py       # [可选运行] 先前保留纯硬件接口交互调试组件
\\\
