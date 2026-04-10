# BioAccess 部署说明（Java + MySQL + Python 推理）

## 组件

| 组件 | 说明 |
|------|------|
| **backend-java** | Spring Boot 3.x，Java 17+；业务编排、MySQL、文件落盘、Thymeleaf 简易页 |
| **inference-python** | FastAPI；仅算法（embedding、`batch_score`、可选视频抽 WAV、向量 compare） |
| **MySQL 8** | 用户、注册任务、核验会话、媒体元数据；用户表内 JSON 存 embedding |

## 环境变量与路径

### Python 推理服务

- **`BIOACCESS_ROOT`**：仓库根目录（需含 `VoiceprintRecognition/`、`FaceBoxes_pytorch_master/`、`arcface_pytorch_main/` 等模型相对路径）。Docker Compose 已设为 `/bioaccess` 并只读挂载仓库。
- **`MODEL_ROOT`**：可选，与 `BIOACCESS_ROOT` 同义；仅挂载模型树时可指向该挂载点。

### Java

- **`spring.datasource.*`**：`application.yml` 或环境变量覆盖（如 Docker / K8s）。
- **`inference.base-url`**：推理服务根 URL，如 `http://inference:8000`。
- **`storage.root`**：注册用户媒体文件根目录；删除用户时会清理其下关联文件与 `media_artifacts` 行。

## Windows / Linux 通用步骤

1. 安装 **JDK 17+**（`JAVA_HOME` 指向 17；项目 `maven.compiler.release` 为 17）。
2. 启动 **MySQL 8**，创建库与用户（与 `application.yml` 一致或自行修改配置）。
3. 在仓库根目录：`docker compose up -d`（MySQL + 推理镜像）；或本机安装 PyTorch 后运行 `uvicorn`（见 `inference-python/README.md`）。
4. `cd backend-java && mvn spring-boot:run`（或 IDE 运行 `BioAccessApplication`）。
5. 浏览器访问 `http://localhost:8080/`（Thymeleaf）；REST 前缀 `/api/...`。

## 模型与 GPU

- 推理可跑 **CPU**（较慢）或 **GPU**（在 Python 进程/容器内配置 CUDA；Spring 不接触 GPU）。
- 生产环境是否允许浏览器采集音视频：需 **HTTPS** 与域名权限策略；本地 `localhost` 调试通常可用 `getUserMedia`。

## 端口与安全组

- 默认：**8080**（Spring）、**3306**（MySQL）、**8000**（推理）。仅对内网或反向代理开放；勿将 MySQL 暴露公网。
- 防火墙 / 安全组：按需放行上述端口；对外只暴露 HTTPS 终止在网关或 Nginx。

## 数据迁移

见仓库 `scripts/migrate_legacy_data.py` 与 `scripts/requirements-migrate.txt`。将 `user.txt` 与 `audio_db` 导入 MySQL 后，可用 `scripts/validate_migration_sample.py` 做人脸向量抽样校验。
