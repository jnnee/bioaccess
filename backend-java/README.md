# BioAccess — Spring Boot 后端

> 💡 **系统全局说明**：请优先参考整个系统根目录的 [主 README](../README.md) 了解完整的双服务架构（Java 负责业务流，Python 负责计算流）与端到端启动方式。

- **Java 17+**（Spring Boot 3.2 必需）。不必单独去官网装 JDK：在 **IntelliJ IDEA** 中即可配置。
  - **File → Project Structure → Project**：Language level / SDK 选 **17**。
  - 若列表里没有 17：**Add SDK → Download JDK…**（或 **Add SDK → JDK…** 指向本机已有安装），选版本 **17**（或 21 LTS 也可）。
  - 用 IDEA 右侧 **Maven** 工具窗口跑 `spring-boot:run` 时，会使用当前模块的 **Project SDK**，与命令行 `mvn -v` 显示的版本可以不一致。
- **MySQL 8**：可先 `docker compose up -d mysql`，与本仓库根目录 `application.yml` 中库名/账号一致（`bioaccess` / `bioaccess`）。
- **Python 推理服务**：默认 `http://localhost:8000`，由 `inference.base-url` 配置。

## 运行

```bash
cd backend-java
mvn spring-boot:run
```

API 示例：

- `GET http://localhost:8080/api/users`
- `POST http://localhost:8080/api/users` JSON：`{ "username": "demo", "voiceEmbedding": [0.1,0.2], "faceEmbedding": null }`

## 与 Python 联调

先启动 `inference-python`（或 `docker compose up inference`）。`InferenceClient` 已封装：

- `voiceBatchScore` / `faceBatchScore` — JSON，`probe` + `gallery[]`
- `voiceEmbedding(bytes, filename, sampleRate)` / `faceEmbedding(bytes, filename)` — **multipart** 对应 `/v1/voice/embedding`、`/v1/face/embedding`
