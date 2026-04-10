# 任务清单：Java Spring Boot 迁移（含 Python 推理服务）

> 实施时在完成后将 `- [ ]` 改为 `- [x]`。

## 阶段 0：环境与仓库

- [x] 新建 `backend-java/`（Spring Boot 3.x，Java 17+）多模块或单模块工程，接入 CI 编译与基础测试。
- [x] 新建 `inference-python/`（或根目录下 `python_service/`）FastAPI 工程，独立 `requirements.txt`（复用父仓库模型子路径）。
- [x] 编写根目录 `docker-compose.yml`：**MySQL** + spring + python inference（开发联调用）。

## 阶段 1：Python **纯算法**服务（不修改权重、无业务逻辑）

- [x] 定义 OpenAPI：健康检查、人脸 embedding、声纹 embedding、**`voice/batch_score` 与 `face/batch_score`**（`probe` + `gallery[]`）；**接口语义为算法 I/O**，不包含「注册业务流程」「用户 ID 落库」。（`compare` 可后续补；人脸 **detect** 已内含于 face/embedding）
- [x] 从 `UI/recognition_logic.py` 等文件中**抽取**模型加载与推理调用链至 `inference-python/app/runtime/bioaccess_models.py`（无 GUI/线程）。
- [x] 路径配置：沿用 **`BIOACCESS_ROOT`**（及同义 **`MODEL_ROOT`**）解析仓库内权重（`inference-python/app/runtime/bioaccess_models.py`，与 `UI/config.py` 相对路径一致）；Compose 已挂载仓库根并设置 `BIOACCESS_ROOT`。
- [x] 实现音频/图片接口：WAV/多格式（soundfile）、PCM s16le；JPEG/PNG 人脸图。
- [x] 声纹侧：**Java 持久化向量**；Python 仅 `predict` / embedding，不写 `register` 音频库落盘。
- [x] 单元测试：`batch_score` / `vector_compare` 固定样例 golden smoke；**embedding** 用 `pytest` 标记在含 torch 权重的环境可选跑（`tests/test_embedding_optional.py`）。

## 阶段 2：Spring Boot 领域与持久化

- [x] **已采纳**：**Python 不连业务库**。**仅使用 MySQL**：Java 分页查询 embedding，调用 Python **`batch_score`** 完成 1:N 打分（人脸、声纹各具备对应端点）；**不设** pgvector 路径，**不设**多策略配置开关。
- [x] 实体：`User`（username + face/voice embedding JSON）、`EnrollmentJob`、`VerificationSession`、`MediaArtifact`（路径/哈希/类型）；JPA + MySQL。
- [x] 实现用户 CRUD 与删除（对齐现有“管理用户”语义）。（基础 `/api/users` 已提供）
- [x] 实现 `InferenceClient`（WebClient）：连接池、超时、重试、结构化日志；已增加 **voiceEmbedding / faceEmbedding** multipart 调用。
- [x] 配置文件：`application.yml`（或等价配置）中仅配置 **`spring.datasource.*`、`inference.base-url`、`storage.root`** 等固定项，**不包含** 1:N 策略切换开关。

## 阶段 3：业务流程对齐

- [x] **注册**：`EnrollmentWorkflowService` 先声纹后人脸；失败时 `EnrollmentJobService.markFailed`（`REQUIRES_NEW`）+ 事务回滚；`POST /api/enrollment`（multipart）。
- [x] **实时核验**：浏览器 multipart 上传音/图；`VerificationWorkflowService` + `VerificationSession`；`POST /api/verify/biometric`。
- [x] **视频核验**：`VideoVerificationService` → Python `/v1/video/extract_wav` → 声纹嵌入 → 声纹 1:N；`POST /api/verify/video`。
- [x] **超时与失败**：`bioaccess.verification.timeout-seconds`（默认 20），画廊匹配与嵌入阶段检查 deadline。

## 阶段 4：数据迁移

- [x] 迁移工具：`scripts/migrate_legacy_data.py`（`user.txt` 人脸向量 + `audio_db/**/*.npy` 均值声纹向量；`database/` 预留扩展）。依赖 `scripts/requirements-migrate.txt`。
- [x] 验证脚本：`scripts/validate_migration_sample.py` 抽样比对 DB 与 `user.txt` 人脸余弦（阈值可调）。

## 阶段 5：前端

- [x] 栈：**Thymeleaf**（`PageController`，`/ui/register`、`/ui/verify`、`/ui/users`）；登录未做（按需后续接 Spring Security）。
- [x] 媒体采集：`getUserMedia` 演示 + **标准 multipart** 上传。**大文件分片与进度条**留作增强（见 `docs/RUNBOOK.md`）。

## 阶段 6：交付

- [x] 部署文档：`docs/DEPLOYMENT.md`（Windows/Linux、环境变量、`BIOACCESS_ROOT`、端口与安全组）。
- [x] 运行手册：`docs/RUNBOOK.md`（与旧版功能对照、REST、阈值、排查）。
- [x] （可选）将本变更 `archive` 到 `openspec/changes/archive/` 的流程在落地后执行。

## 依赖与阻塞项

- [x] 浏览器采集音视频：生产需 **HTTPS** / 权限策略（已写入 `docs/DEPLOYMENT.md`）。
- [x] GPU：部署在 **Python** 侧；Spring 仅编排（已写入 `docs/DEPLOYMENT.md`）。

## CI

- [x] `.github/workflows/bioaccess-ci.yml`：JDK 17 `mvn test` + Python `pytest`（batch_score / vector_compare）。
