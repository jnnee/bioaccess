## Why

当前后端代码存在分层不够清晰的问题。Controller 直接调用业务逻辑，Service 层缺少接口抽象，DTO 与实体混用。这种结构导致代码难以测试、扩展和维护。引入 Spring Boot 标准的三层架构（Controller → Service Interface → Service Implementation）可解决此问题。

## What Changes

- 将现有 Controller 中的业务逻辑提取到 Service 层
- 创建 Service 接口层，每个业务模块对应一个 Interface
- 创建 Service 实现层（Impl），实现接口的具体业务逻辑
- 规范 DTO 命名与使用：Request/Response 类独立存放
- 统一异常处理机制，使用自定义业务异常类
- 添加服务层单元测试基础设施

## Capabilities

### New Capabilities
- `backend-layer-refactor`: 后端分层重构规范，定义 Controller、Service 接口、Service 实现的结构与交互规范

### Modified Capabilities
- `user-management`: 用户管理接口实现方式调整
- `enrollment`: 登记流程服务层重构
- `verification`: 验证流程服务层重构

## Impact

- 涉及文件：UserController、EnrollmentController、VerificationController 及对应 Service
- API 保持不变，前端无需调整
- 需要更新相关单元测试