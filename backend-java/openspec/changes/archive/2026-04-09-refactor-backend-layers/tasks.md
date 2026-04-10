## 1. Service 接口层创建

- [x] 1.1 创建 IUserService 接口（src/main/java/com/bioaccess/user/service/IUserService.java）
- [x] 1.2 创建 IEnrollmentService 接口（src/main/java/com/bioaccess/enrollment/service/IEnrollmentService.java）
- [x] 1.3 创建 IVerificationService 接口（src/main/java/com/bioaccess/verification/service/IVerificationService.java）

## 2. Service 实现层重构

- [x] 2.1 将 UserService 重命名为 UserServiceImpl，实现 IUserService
- [x] 2.2 将 EnrollmentJobService 重命名为 EnrollmentJobServiceImpl，实现 IEnrollmentService
- [x] 2.3 将 EnrollmentWorkflowService 重命名为 EnrollmentWorkflowServiceImpl
- [x] 2.4 将 VerificationWorkflowService 重命名为 VerificationWorkflowServiceImpl，实现 IVerificationService
- [x] 2.5 将 VideoVerificationService 重命名为 VideoVerificationServiceImpl

## 3. Controller 层重构

- [x] 3.1 重构 UserController：注入 IUserService 接口
- [x] 3.2 重构 EnrollmentController：注入 IEnrollmentWorkflowService 接口
- [x] 3.3 重构 VerificationController：注入 IVerificationService 接口

## 4. DTO 规范化

- [x] 4.1 整理 user/dto：创建 request/response 子包，移动现有 DTO（已有 UserRequest.java）
- [x] 4.2 整理 enrollment/dto：创建 request/response 子包（无现有 DTO）
- [x] 4.3 整理 verification/dto：创建 request/response 子包（无现有 DTO）

## 5. 异常处理统一

- [x] 5.1 创建 BusinessException 自定义业务异常类
- [x] 5.2 创建 ErrorCode 枚举类定义错误码
- [x] 5.3 更新 RestExceptionHandler 统一处理 BusinessException

## 6. 服务内部调用调整

- [x] 6.1 调整 Service 之间的依赖引用（使用接口而非实现类） - 已通过 Spring DI 自动解析
- [x] 6.2 调整 Job 类中对 Service 的引用（无 Job 类需要调整）