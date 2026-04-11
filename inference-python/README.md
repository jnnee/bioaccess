# BioAccess — Python 推理服务（仅算法）

> 💡 **系统全局说明**：请优先参考整个系统根目录的 [主 README](../README.md) 了解全量组件结构。本服务为纯算法隔离层，专门向 Java 后端开放计算能力，不处理业务及用户存储。

当前提供：

- `GET /health`：检查 `BIOACCESS_ROOT` 下关键路径是否存在。
- `POST /v1/voice/batch_score`、`POST /v1/face/batch_score`：对已给出的向量做 **余弦相似度**（Java 从 MySQL 拉 gallery 后调用）。
- `POST /v1/voice/embedding`：multipart 字段 **`file`**（`.wav` / `.flac` 等，由 soundfile 读取；或原始 **PCM s16le mono**，文件名需体现 `.pcm`，query `sample_rate` 默认 16000）→ 调用仓库内 **MVectorPredictor.predict**。
- `POST /v1/face/embedding`：multipart **`file`**（JPEG/PNG）→ **FaceBoxes** 裁脸 + **Arcface.get_embedding**。

## 环境变量

- **`BIOACCESS_ROOT`**：仓库根目录（含 `VoiceprintRecognition/`、`FaceBoxes_pytorch_master/`、`arcface_pytorch_main/`）。未设置时默认为本目录的上一级目录（即把 `inference-python` 放在仓库根下时使用）。

## 本地运行（仅轻量 API，不含深度学习）

```bash
cd inference-python
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 本地运行（含 embedding，需 PyTorch + 仓库依赖）

在**仓库根目录**已 `pip install -r requirements.txt` 并安装好 **torch** 后：

```bash
cd inference-python
pip install -r requirements.txt -r requirements-ml.txt
set BIOACCESS_ROOT=D:\app\IdeaProjects\bioAccess
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

推荐直接在宿主机本地运行推理服务，不使用 Docker。这样更方便安装 PyTorch、调试模型依赖和定位路径问题。

## 测试

```bash
pytest -q
```
