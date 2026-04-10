## Why

当前注册页面（register.html）的声纹录入仅支持文件上传（`<input type="file">`），而核验页面（verify.html）已实现实时录音功能。为了保持功能一致性并提升用户体验，用户在注册时也应能像核验一样直接录音，无需事先准备音频文件。

## What Changes

- 在注册页面声纹音频输入区域增加"录音"按钮
- 使用浏览器 MediaDevices API 调用麦克风
- 录音 4 秒后自动停止，生成音频文件
- 保留原有的文件上传功能作为备选
- 上传时支持多种音频格式，后端自动转码处理

## Capabilities

### New Capabilities
- `voice-recording-in-register`: 用户注册时可以选择从麦克风实时录音，或从文件上传音频

### Modified Capabilities
- `user-enrollment`: 声纹录入支持录音或上传
- `audio-format-handling`: 支持多种音频格式上传

## Impact

- 前端 register.html 需要修改（添加录音功能）
- 后端无需改动（现有转码逻辑已支持）
- 用户可选择更便捷的录音方式或继续使用文件上传