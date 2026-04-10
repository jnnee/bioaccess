## Context

当前项目采用较为扁平的架构：
- Controller 直接处理业务逻辑
- Service 类既是接口也是实现，职责混杂
- DTO 分散在不同包中，命名不统一
- 缺乏统一的异常处理机制

目标：遵循 Spring Boot 最佳实践，建立清晰的分层架构。

## Goals / Non-Goals

**Goals:**
- 明确 Controller 层职责：接收请求、参数校验、调用 Service、返回 Response
- 建立 Service 接口层：定义业务抽象，与实现解耦
- 建立 Service 实现层：具体业务逻辑实现
- 统一 DTO 管理：Request/Response 分离，命名规范
- 统一异常处理：自定义业务异常 + 全局异常处理器

**Non-Goals:**
- 不修改现有 API 接口路径和参数
- 不重构数据模型（Entity/Repository 层）
- 不引入新的外部依赖

## Decisions

### 1. 分层结构决策

**选择**: 采用 `controller → service interface → service impl` 三层结构

**理由**:
- Spring Boot 官方推荐架构
- 便于单元测试（接口可 mock）
- 职责清晰，便于维护和扩展

**备选**: 简化两层结构（Controller + Service），但缺乏抽象层，长期维护成本高

### 2. DTO 存放位置

**选择**: 独立 dto 包，按模块划分（如 user/dto、enrollment/dto）

**理由**:
- 模块内聚性强
- 避免跨模块引用导致的耦合

### 3. 异常处理策略

**选择**: 自定义业务异常类 + @ControllerAdvice 全局处理

**理由**:
- 可区分业务异常与系统异常
- 统一错误响应格式，便于前端处理

## Migration Plan

1. **阶段一**：创建 Service 接口层
   - 为每个业务模块创建 Interface（如 IUserService）
   - 将现有 Service 类重命名为 *ServiceImpl

2. **阶段二**：重构 Controller
   - Controller 只负责请求/响应转换
   - 注入 Service 接口而非实现类

3. **阶段三**：规范 DTO
   - 整理现有 DTO，按模块归类
   - 补全缺失的 Response 类

4. **阶段四**：统一异常处理
   - 创建自定义异常类
   - 完善全局异常处理器

## Risks / Trade-offs

- [Risk] 大量文件变动可能导致合并冲突 → [Mitigation] 分模块逐步迁移，每次提交最小化
- [Risk] 单元测试需要同步更新 → [Mitigation] 同步更新测试代码，确保覆盖率
- [Trade-off] 开发周期增加 vs 长期可维护性提升 → 长期收益大于短期成本