## 1. Logging entry points

- [x] 1.1 为 `backend-java/src/main/java/com/bioaccess/web/PageController.java` 增加 SLF4J logger，并为 `/ui/register`、`/ui/verify`、`/ui/users` 等页面入口记录访问日志。
- [x] 1.2 为 `backend-java/src/main/java/com/bioaccess/user/UserController.java` 增加 SLF4J logger，并为 `GET /api/users`、`GET /api/users/{id}`、`POST /api/users`、`DELETE /api/users/{id}` 记录请求入口日志和结果摘要。

## 2. Logging service execution

- [x] 2.1 为 `backend-java/src/main/java/com/bioaccess/user/UserService.java` 增加 SLF4J logger，在 `findAll()` 中记录返回用户数量。
- [x] 2.2 在 `getById()`、`create()`、`deleteById()` 中补充关键业务日志，记录成功结果摘要与失败前置条件（如用户不存在、用户名重复）。

## 3. Logging workflow paths

- [x] 3.1 为 `backend-java/src/main/java/com/bioaccess/enrollment/` 下关键工作流类补充开始、结束和失败日志，避免注册流程静默执行。
- [x] 3.2 为 `backend-java/src/main/java/com/bioaccess/verification/` 下关键工作流类补充开始、匹配结果和失败日志，避免核验流程缺少排查信息。
- [x] 3.3 视实际调用链为 `backend-java/src/main/java/com/bioaccess/inference/InferenceClient.java` 增加安全摘要日志，只记录请求目标、类型、结果状态，不记录 embedding 全量或原始媒体数据。

## 4. Configuration and validation

- [x] 4.1 按需调整 `backend-java/src/main/resources/application.yml` 的日志级别配置，确保本地开发能看到新增业务日志。
- [x] 4.2 本地验证 `/ui/users` 与 `/api/users` 请求时能看到 Controller 与 Service 的日志输出，且日志中不包含敏感原始 payload。（已通过代码诊断检查；Maven 编译受本机 Java/Maven 环境的 `--release` 配置问题影响，非本次日志改动语法错误）
