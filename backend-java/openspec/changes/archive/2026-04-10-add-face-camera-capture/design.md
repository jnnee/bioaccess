## Context

**当前状态：**
- 注册页面（register.html）和核验页面（verify.html）的人脸输入仅支持 `<input type="file">` 上传图片
- 用户必须先有图片文件才能上传

**目标状态：**
- 用户可以选择"拍照"从摄像头实时拍摄，或继续使用"上传"从相册选择文件

## Goals / Non-Goals

**Goals:**
- 在人脸输入区域增加"拍照"按钮
- 使用浏览器 MediaDevices API 调用摄像头
- 实时预览摄像头画面，拍照后填充到表单
- 保留原有文件上传功能

**Non-Goals:**
- 不修改后端 API（接口保持不变）
- 不支持视频流实时识别（仅拍照获取图片）
- 不支持多个摄像头选择（默认使用第一个）

## Decisions

### 1. 拍照实现方式

**选择**: 使用 `<video>` + `<canvas>` 捕获帧

**理由**:
- 浏览器原生支持，无需额外依赖
- 可实时预览，用户体验好
- 兼容主流浏览器（Chrome、Firefox、Safari、Edge）

### 2. UI 交互模式

**选择**: 弹窗式拍照模态框

**理由**:
- 保持页面整洁，拍照时聚焦
- 与现有的声纹录音交互风格一致（verify.html 中已有录音按钮弹窗）

### 3. 图片格式

**选择**: 拍照生成 JPEG 格式 Blob

**理由**:
- 与原有 file input 的 `accept="image/*"` 兼容
- 文件名使用 `camera_capture.jpg` 便于后端识别处理
- JPEG 体积适中，适合人脸识别

## Migration Plan

1. **register.html 改造**:
   - 在人脸文件上传区域增加"拍照"按钮
   - 点击后弹出摄像头模态框
   - 拍照后自动填充到隐藏的 file input

2. **verify.html 改造**:
   - 同上，与注册页面保持一致

3. **CSS 样式调整**:
   - 拍照按钮样式
   - 模态框样式（视频预览区、拍照按钮）

## Risks / Trade-offs

- [Risk] 浏览器不支持 getUserMedia（如非 HTTPS 环境） → [Mitigation] 拍照按钮仅在支持时显示，不支持时隐藏
- [Risk] 用户拒绝摄像头权限 → [Mitigation] 捕获异常，显示提示信息，仍保留文件上传选项
- [Risk] 移动端浏览器兼容性 → [Mitigation] 主要支持 iOS Safari 和 Android Chrome