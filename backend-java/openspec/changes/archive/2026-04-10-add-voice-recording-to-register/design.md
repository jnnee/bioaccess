## Context

**当前状态：**
- register.html 的声纹录入仅支持 `<input type="file">` 上传
- verify.html 已实现录音功能（148-171行）

**目标状态：**
- register.html 增加"录音"按钮，与 verify.html 功能一致
- 支持多种音频格式上传，后端自动转码

## Goals / Non-Goals

**Goals:**
- 在声纹音频输入区域增加"录音"按钮
- 使用浏览器 MediaDevices API 调用麦克风
- 录音 4 秒后自动生成音频文件
- 保留原有文件上传功能

**Non-Goals:**
- 不修改后端音频处理逻辑
- 不支持自定义录音时长（固定 4 秒）
- 不支持音频剪辑或编辑

## Decisions

### 1. 录音实现方式

**选择**: 完全复用 verify.html 的录音实现

**理由**:
- 已验证可行
- 用户体验一致
- 代码复用减少维护成本

### 2. 音频格式支持

**选择**: 前端接受多种格式，后端处理转码

**理由**:
- 前端接受 `audio/*` 让用户选择更自由
- 后端已有 ffmpeg 转码能力
- 与现有逻辑一致

### 3. UI 交互模式

**选择**: 与 verify.html 一致的按钮式交互

**理由**:
- 功能一致性
- 减少用户学习成本
- 保持界面简洁

## Migration Plan

1. **register.html 改造**:
   - 在声纹文件上传区域增加"录音"按钮（与 verify.html 一致）
   - 复制 verify.html 的录音逻辑 JavaScript
   - 处理录音结果填充到 file input

2. **CSS 样式调整**:
   - 复用 verify.css 中 btn-mic 相关样式
   - 或创建通用样式供两处使用

## Risks / Trade-offs

- [Risk] 浏览器不支持 getUserMedia（如非 HTTPS 环境）→ [Mitigation] 录音按钮仅在支持时显示
- [Risk] 用户拒绝麦克风权限 → [Mitigation] 捕获异常，显示提示，仍保留文件上传
- [Risk] 录音 4 秒可能不够 → [Mitigation] 固定时长简化实现，后续可扩展