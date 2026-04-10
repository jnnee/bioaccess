## Why

当前人脸录入只能通过上传图片文件（`<input type="file">`），用户无法直接从设备摄像头实时拍摄照片。这限制了使用场景，特别是在移动端或需要现场拍照的情况下，用户必须先拍摄照片保存后再上传，体验不够流畅。

## What Changes

- 在注册页面和核验页面的人脸输入区域增加"拍照"按钮
- 使用浏览器 MediaDevices API 调用设备摄像头
- 实时预览摄像头画面，支持拍照捕获
- 保留原有的文件上传功能作为备选

## Capabilities

### New Capabilities
- `face-camera-capture`: 用户可以选择从摄像头实时拍摄人脸照片，或从相册上传图片文件

### Modified Capabilities
- `user-enrollment`: 用户注册时的人脸录入支持拍照或上传
- `biometric-verification`: 核验时的人脸输入支持拍照或上传

## Impact

- 前端 register.html、verify.html 需要修改
- 后端无需改动（API 接口保持不变）
- 用户可选择更便捷的拍照方式或继续使用文件上传