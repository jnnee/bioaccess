## Why

当前 `backend-java` 缺少统一、可观察的业务日志输出。排查接口是否命中、服务是否执行、数据库查询是否完成时，主要只能依赖 Spring 框架默认日志，难以快速定位问题，因此需要为 Java 后端补充基于 SLF4J 的结构化应用日志。

## What Changes

- 为 `backend-java` 的 Controller、Service 等关键业务入口增加 SLF4J 日志。
- 明确日志记录范围，包括页面访问、REST 接口调用、关键业务结果与异常路径。
- 统一日志使用方式，避免直接使用 `System.out.println` 或零散日志风格。
- 补充日志配置说明，使本地开发时可以稳定查看应用日志输出。

## Capabilities

### New Capabilities
- `backend-logging`: 规范 Java 后端在请求入口、业务处理和失败路径中的 SLF4J 日志记录行为。

### Modified Capabilities
- 无

## Impact

- 影响代码：`backend-java/src/main/java/com/bioaccess/**`
- 影响配置：`backend-java/src/main/resources/application.yml` 及相关日志配置
- 影响运行排查方式：本地开发和接口联调时将通过应用日志定位请求与业务执行路径
- 不涉及外部 API 协议变更，不改变现有接口入参与出参
