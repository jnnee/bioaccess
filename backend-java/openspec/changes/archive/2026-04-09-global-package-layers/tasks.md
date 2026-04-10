## 1. 创建目标包结构

- [x] 1.1 创建 controller/ 包目录
- [x] 1.2 创建 service/ 包目录
- [x] 1.3 创建 entity/ 包目录
- [x] 1.4 创建 repository/ 包目录
- [x] 1.5 创建 dto/ 包目录
- [x] 1.6 创建 common/ 包目录（含 exception/ 子包）

## 2. 移动 Entity 类

- [x] 2.1 移动 User.java 到 entity/
- [x] 2.2 移动 EnrollmentJob.java 到 entity/
- [x] 2.3 移动 VerificationSession.java 到 entity/
- [x] 2.4 移动 MediaArtifact.java 到 entity/

## 3. 移动 Repository 接口

- [x] 3.1 移动 UserRepository.java 到 repository/
- [x] 3.2 移动 EnrollmentJobRepository.java 到 repository/
- [x] 3.3 移动 VerificationSessionRepository.java 到 repository/
- [x] 3.4 移动 MediaArtifactRepository.java 到 repository/

## 4. 移动 Service 接口和实现

- [x] 4.1 移动 IUserService.java 到 service/
- [x] 4.2 移动 UserServiceImpl.java 到 service/
- [x] 4.3 移动 IEnrollmentService.java 到 service/
- [x] 4.4 移动 EnrollmentJobServiceImpl.java 到 service/
- [x] 4.5 移动 IEnrollmentWorkflowService.java 到 service/
- [x] 4.6 移动 EnrollmentWorkflowServiceImpl.java 到 service/
- [x] 4.7 移动 IVerificationService.java 到 service/
- [x] 4.8 移动 VerificationWorkflowServiceImpl.java 到 service/

## 5. 移动 Controller

- [x] 5.1 移动 UserController.java 到 controller/
- [x] 5.2 移动 EnrollmentController.java 到 controller/
- [x] 5.3 移动 VerificationController.java 到 controller/
- [x] 5.4 移动 PageController.java 到 controller/
- [x] 5.5 移动 RestExceptionHandler.java 到 controller/

## 6. 移动 DTO

- [x] 6.1 移动 user/UserRequest.java 到 dto/user/

## 7. 移动 common 类

- [x] 7.1 移动 common/exception/ 到 common/
- [x] 7.2 移动 config/ 到根目录（保持不变）

## 8. 更新 package 声明和 import

- [x] 8.1 更新所有 entity 类的 package 和 import
- [x] 8.2 更新所有 repository 类的 package 和 import
- [x] 8.3 更新所有 service 类的 package 和 import
- [x] 8.4 更新所有 controller 类的 package 和 import
- [x] 8.5 更新所有 dto 类的 package 和 import

## 9. 清理原包目录

- [x] 9.1 删除空的 user/ 目录
- [x] 9.2 删除空的 enrollment/ 目录（保留 Entity）
- [x] 9.3 删除空的 verification/ 目录（保留 Entity）
- [x] 9.4 删除空的 media/ 目录（保留 Entity）
- [x] 9.5 验证编译通过（需要 Java 17+ 环境）