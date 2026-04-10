## Context

**当前状态（重构前）：**
- 代码按功能模块组织：user/、enrollment/、verification/、inference/、matching/、media/、storage/
- 每个模块内混合存放：Controller、Service、DTO、Entity、Repository

**目标状态（重构后）：**
```
src/main/java/com/bioaccess/
├── controller/      # 所有 Controller
│   ├── UserController.java
│   ├── EnrollmentController.java
│   └── VerificationController.java
├── service/        # 所有 Service 接口和实现
│   ├── IUserService.java
│   ├── UserServiceImpl.java
│   ├── IEnrollmentService.java
│   ├── EnrollmentJobServiceImpl.java
│   └── ...
├── dto/            # 所有 DTO（按子模块划分子包）
│   ├── user/
│   │   └── UserRequest.java
│   └── ...
├── entity/         # 所有 Entity（数据库模型）
│   ├── User.java
│   ├── EnrollmentJob.java
│   └── ...
├── repository/     # 所有 Repository 接口
│   ├── UserRepository.java
│   └── ...
├── config/        # 配置类
├── common/        # 公共工具类、异常类
└── inference/     # 外部服务客户端（保持独立）
```

## Goals / Non-Goals

**Goals:**
- 建立清晰的全局分层结构：controller → service → repository → entity
- 每个包职责单一，便于理解和维护
- 统一代码组织风格，符合 Java 社区常规实践

**Non-Goals:**
- 不修改任何业务逻辑
- 不改变 API 接口路径
- 不引入新的外部依赖

## Decisions

### 1. 包层次结构决策

**选择**: `com.bioaccess.controller` 等全局包

**理由**:
- Spring 社区最常见的分层方式
- 便于快速定位代码（要找 Controller → controller 包）
- IDE 支持良好

### 2. 第三方客户端放置

**选择**: inference/ 保持独立，不放入 service/

**理由**:
- InferenceClient 是外部服务封装，属于基础设施层
- 与业务 Service 职责不同，单独存放更清晰

### 3. common/ 包内容

**选择**: 将 exception/ 放入 common/

**理由**:
- 异常类是跨模块共享的公共代码
- 放置在 common/ 便于全局访问

## Migration Plan

1. **阶段一**：创建目标包结构（controller/、service/、dto/、entity/、repository/、common/）
2. **阶段二**：移动 Entity 到 entity/ 包
3. **阶段三**：移动 Repository 到 repository/ 包
4. **阶段四**：移动 Service 接口和实现到 service/ 包
5. **阶段五**：移动 Controller 到 controller/ 包
6. **阶段六**：移动 DTO 到 dto/ 包
7. **阶段七**：更新所有类的 package 声明和 import 引用
8. **阶段八**：删除空的原模块包（user/、enrollment/、verification/）

## Risks / Trade-offs

- [Risk] 大量文件移动可能导致 Git 历史断裂 → [Mitigation] 使用 `git mv` 保持历史
- [Risk] import 路径修改可能遗漏 → [Mitigation] 逐包验证编译通过
- [Risk] IDE 索引需要重建 → [Mitigation] 重启 IDE 或刷新项目