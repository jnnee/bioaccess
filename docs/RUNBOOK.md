# BioAccess 运行手册（与旧 Tkinter 对照）

## 功能对照（概要）

| 能力 | 旧版（Tkinter / 本地脚本） | 新版（Spring + Python） |
|------|---------------------------|-------------------------|
| 用户注册（声 + 脸） | 本地逻辑 + 写盘 / 向量 | `POST /api/enrollment`（multipart）或 `/ui/register`；Java 先声后人脸嵌入，事务失败标记 `enrollment_jobs` |
| 1:N 识别 | 本地遍历 / 旧库存储 | Java 分页读 MySQL，`batch_score` 在 Python 侧打分 |
| 实时核验（声 + 图） | 单机流程 | `POST /api/verify/biometric` 或 `/ui/verify` |
| 视频核验 | `process_video_*` 等 | `POST /api/verify/video` → Python 抽 WAV（moviepy）→ 声纹嵌入 → 库内声纹匹配 |
| 用户管理 | Tk 界面 | `GET/DELETE /api/users` 或 `/ui/users`；删除会清 `media_artifacts` 与 `storage.root` 下文件 |
| 超时 | `VERIFICATION_TIMEOUT_SECONDS` 等 | `bioaccess.verification.timeout-seconds`（默认 20），核验流程中多次检查 deadline |

## 常用 REST

- `POST /api/enrollment`：`username`、`voice`、`face`（multipart）
- `POST /api/verify/biometric`：`voice`、`face`
- `POST /api/verify/video`：`video`
- `GET /api/users`，`DELETE /api/users/{id}`
- `GET /health`（Python），Spring 无单独 health 时可加 Actuator（按需）

## 阈值（调参）

`application.yml`：

- `bioaccess.threshold.voice-min-cosine`
- `bioaccess.threshold.face-min-cosine`
- `bioaccess.match.gallery-batch-size`（单次 `batch_score` 画廊条数）

## 故障排查

1. **推理连接失败**：检查 `inference.base-url`、容器网络、防火墙。
2. **嵌入/模型报错**：确认 `BIOACCESS_ROOT` 指向含权重的仓库根；权重路径与 `inference-python/app/runtime/bioaccess_models.py` 一致。
3. **MySQL JSON / H2 测试**：生产用 MySQL；测试 profile 使用 H2 `MODE=MySQL`。
4. **注册冲突**：用户名已存在返回 **409**；`enrollment_jobs` 中为 `FAILED` 并带 `error_message`。

## 媒体与前端说明

- Thymeleaf 页使用标准 **`fetch` + multipart**，未实现大文件分片；超大视频建议后续加分片或直传对象存储。
- `/ui/verify` 中「麦克风」演示生成 **WebM**，与后端期望的 **WAV** 可能不一致，生产请以文件上传或后端增加格式支持为准。
