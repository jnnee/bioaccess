## ADDED Requirements

### Requirement: 全局分层包结构
系统 SHALL 采用全局分层包结构，按照功能类型组织代码，而非按业务模块组织。

#### Scenario: 启动应用后，所有 Controller 可正常访问
- **WHEN** 应用启动后访问 GET /api/users
- **THEN** UserController 正常响应，返回用户列表

### Requirement: Controller 存放于 controller/ 包
所有 Controller 类 SHALL 存放在 `com.bioaccess.controller` 包或其子包中。

#### Scenario: UserController 位置
- **WHEN** 查看 UserController 类定义
- **THEN** package 声明为 `package com.bioaccess.controller;`

### Requirement: Service 接口和实现存放于 service/ 包
所有 Service 接口和实现类 SHALL 存放在 `com.bioaccess.service` 包中。

#### Scenario: IUserService 位置
- **WHEN** 查看 IUserService 接口定义
- **THEN** package 声明为 `package com.bioaccess.service;`

### Requirement: Entity 存放于 entity/ 包
所有实体类 SHALL 存放在 `com.bioaccess.entity` 包中。

#### Scenario: User 实体位置
- **WHEN** 查看 User 类定义
- **THEN** package 声明为 `package com.bioaccess.entity;`

### Requirement: Repository 存放于 repository/ 包
所有 Repository 接口 SHALL 存放在 `com.bioaccess.repository` 包中。

#### Scenario: UserRepository 位置
- **WHEN** 查看 UserRepository 接口定义
- **THEN** package 声明为 `package com.bioaccess.repository;`

### Requirement: DTO 存放于 dto/ 包
所有 DTO 类 SHALL 存放在 `com.bioaccess.dto` 包或其子包中。

#### Scenario: UserRequest 位置
- **WHEN** 查看 UserRequest 类定义
- **THEN** package 声明为 `package com.bioaccess.dto;`

### Requirement: 公共代码存放于 common/ 包
公共异常类、工具类 SHALL 存放在 `com.bioaccess.common` 包中。

#### Scenario: BusinessException 位置
- **WHEN** 查看 BusinessException 类定义
- **THEN** package 声明为 `package com.bioaccess.common.exception;`

### Requirement: API 路径保持不变
移动类后，所有 API 端点路径 SHALL 保持不变。

#### Scenario: 用户 API 访问
- **WHEN** 客户端访问 GET /api/users
- **THEN** 无论 UserController 在哪个包，路径均为 /api/users