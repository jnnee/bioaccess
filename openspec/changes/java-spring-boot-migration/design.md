# 设计：Java Spring Boot + Python 纯算法服务

## 0. 职责边界（硬性约定）

| 归属 | 负责内容 |
|------|----------|
| **Java（Spring Boot）** | 全部**业务逻辑**：用户与权限、注册/核验**流程**、会话与超时策略、与前端交互的 API、**声纹库/人脸库的读写与版本管理**、审计日志、调用 Python 的编排与重试 |
| **Python（独立进程）** | **仅识别相关算法**：模型加载、预处理、推理；输入为规范化负载（图像字节、音频 PCM、可选：已有向量）；输出为**算法结果**（人脸框、512 维 embedding、声纹相似度分数等）；**无用户表、无业务状态机、不直接对接终端业务规则** |

现有 `UI/recognition_logic.py`、`UI/registration_logic.py` 里混合了**线程循环、超时、GUI 队列**等，迁移时应**只抽取其底层的 FaceBoxes / ArcFace / MVector 调用链**到新服务；流程控制留在 Java 重写，而不是整体搬运 Python 文件。

若当前声纹 `register` 在 Python 内写 `.npy` 文件，应逐步改为：**Python 只返回特征向量或中间结果，由 Java 持久化**（或由 Java 传入「本次写入目标路径」仅作部署过渡，最终仍以 Java 拥有数据为准）。

## 1. 总体架构

```text
[Browser / 前端]  <--HTTP-->  [Spring Boot API]
                                   |
                    +--------------+--------------+
                    |                             |
             [关系型 DB]                  [Python 算法服务]
             用户/会话/审计                  仅：模型 + 推理
           人脸/声纹库存储                     |
                    |                    （无业务库表）
             [文件存储/对象存储]         Spring 上传/下传的
             （由 Java 管理路径）         图像与音频字节流
```

- **Spring Boot**：认证授权、业务 API、注册/核验**流程编排**、持久化、决定**何时**、**以何顺序**调用 Python 的哪个算法接口。
- **Python 算法服务**：薄 HTTP/gRPC 层 + **纯函数式**推理封装（同一请求内无跨用户业务副作用）；尽量复用 ArcFace / FaceBoxes / MVectorPredictor 等已有类，**不**复用 Tkinter 队列与 `app_instance` 状态。
- **模型与权重**：仍从现有路径加载；部署时通过环境变量或挂载卷指定 `MODEL_ROOT`，**不改 checkpoint 内容**。

## 2. Python 侧：仅算法 API（推荐形态）

### 2.1 新建 `inference_service`（或与 `UI` 平级）

使用 **FastAPI**（或 Flask）暴露**无状态、可组合的**端点，由 **Java 编排**。示例（可调整命名，但语义应保持在「算法」层）：

- `GET /health`：模型是否就绪、设备信息（仅运维观测）。
- `POST /v1/face/detect`：图像 → 人脸框列表（或裁剪后的人脸图 base64，按约定）。
- `POST /v1/face/embedding`：人脸图 → **embedding 向量**（浮点数组）。
- `POST /v1/voice/embedding`：PCM/WAV（16 kHz mono）→ **声纹特征向量**（或与现 MVector 一致的中间表示）。
- `POST /v1/voice/compare`：**两段音频或两个向量** → 分数（或「accept/reject」阈值由 **Java 配置**传入，Python 只算距离/分数）。

**比对「注册过的人是谁」**：由 **Java** 从 **MySQL** 读出库内向量（可分页），调用 Python **`batch_score(probe, gallery[])`**；**用户 ID 与库管理始终在 Java**，Python 不知道业务意义上的「用户名」，除非 Java 仅以字符串标签随请求传入用于日志（可选）。

### 2.2 与现有代码的关系

- **禁止**改模型结构；允许**从旧模块拷贝/提取**最小必要代码到新包，去掉 GUI、线程、超时、文件业务路径写死。
- 采集（摄像头/麦克风）在 **浏览器或 Java 侧**完成，字节流交给 Python **只做推理**；Python 服务**不**承担 OpenCV 长期拉流业务，除非单独定义「仅算法预览」且仍无业务状态。

## 3. Java 侧：模块划分（建议）

- `api`：REST Controller，DTO，校验。
- `domain`：聚合根（User、Enrollment、VerificationSession）。
- `inference`：Python 客户端（`WebClient`/`RestTemplate`），熔断、超时、重试。
- `storage`：JPA/MyBatis + 文件存储抽象（本地磁盘 / MinIO）。
- `migration`：一次性脚本：将现有 `user.txt`、`database/**`、`VoiceprintRecognition/audio_db/**` 导入 DB 与统一存储布局。

## 4. API 形状（示例，非最终）

| 资源 | 方法 | 说明 |
|------|------|------|
| `/api/users` | POST | 创建用户元数据 |
| `/api/enrollments` | POST | 启动注册任务（人脸+声纹） |
| `/api/verifications` | POST | 启动核验会话 |
| `/api/jobs/{id}` | GET | 查询异步任务进度 |

内部调用 Python 时使用**短生命周期**同步接口 + **长任务**可拆为：Java 建任务 → 轮询 Python 或 Spring 异步执行。

## 5. 数据模型演进

- **阶段 A**：DB 仅存用户与路径映射，向量与图片仍落在文件系统（与现网接近）。
- **阶段 B（本变更）**：**声纹/人脸 embedding 与 `user_id` 等业务主键一同落在 MySQL**（列类型可用 `JSON`/`BLOB` 存 float 数组序列化结果，按团队约定选型）；图片仍可走对象存储，库里只存 URL 或路径。不影响「模型不改」前提，属于存储方式迁移。

### 5.1 与「整个人员库」做 1:N 比对——**已采纳方案（仅 MySQL + Python）**

约定：**向量与业务主键在 MySQL；Java 负责流程与裁决；Python 只算 embedding 与批量分值，不访问数据库。** 本阶段**不**引入 PostgreSQL/pgvector，**不**使用 `application.yml` 等配置在多种 1:N 策略间切换。

**流程骨架**

1. 前端采集 → **Java** 收数据 → 调 Python **`/v1/voice/embedding`**（或人脸 **`/v1/face/embedding`**）得到 **probe**。
2. **全库比对**：Java **`SELECT user_id, embedding ... FROM ...`**（**可分页**，避免单次请求体积过大）；对每个批次调用 Python **`/v1/voice/batch_score`**（或人脸侧对称接口 **`/v1/face/batch_score`**），body 为 `probe` + `gallery[]`；Python **仅返回分数或距离列表**；Java 跨批次合并结果、取全局最佳、与阈值比较并写审计。

**明确不纳入本方案**

- Python 使用只读账号直连业务库做 1:N（**不采用**）。
- 库内向量索引（如 pgvector、专用向量库）留待**未来独立变更**，不在此 OpenSpec 范围内实现。

**小结**

| 项目 | 取值 |
|------|------|
| 业务库 | MySQL |
| Python 访问业务库 | 否 |
| 1:N 打分 | Java 查 MySQL + Python `batch_score` |

## 6. 安全与运维

- Spring 与 Python 之间建议 **内网 + mTLS 或共享密钥**。
- 上传大小限制、病毒扫描（可选）、临时文件定期清理。
- 结构化日志 traceId 贯穿 Java → Python。

## 7. 与当前主程序差异说明

- 仓库当前 `main_app.py` 为 **Tkinter** GUI；迁移后以 **Web/API** 为主。若你坚持使用 PyQt 桌面端，可保留 PyQt 仅作**壳**，通过 HTTP 调 Spring，但不在本变更首选路径中。

## 8. 验收关注点

- 端到端：注册 → 核验成功/失败路径与灯光/外设（若有）可通过 MQTT/串口服务等**另接适配器**，不阻塞核心迁移。
