## ATDD 验收测试优先开发

### 为什么用 ATDD

当前前端返回 JSON 后直接显示原始数据，用户（特别是非技术人员）无法理解操作结果。需要：
- **友好消息**：用通俗语言表达成功/失败
- **保留 JSON**：为技术人员保留原始输出

### ATDD 流程

```
1. 先写验收测试（RED）    → 定义期望行为
2. 实现功能（GREEN）      → 让测试通过
3. 重构代码（REFACTOR）   → 保持整洁
```

### 验收测试场景

```typescript
// register.html 场景
scenarios: [
  "注册成功时显示成功图标和绿色消息",
  "注册失败时显示失败图标和红色消息（带原因）",
  "JSON 输出始终保留在消息下方",
  "网络错误时显示友好的错误提示"
]

// verify.html 场景  
scenarios: [
  "核验成功时显示匹配结果",
  "核验失败时显示不匹配提示",
  "显示相似度分数（百分比）",
  "JSON 输出始终保留"
]
```

## What Changes

- 修改 register.html 的响应处理逻辑
- 修改 verify.html 的响应处理逻辑
- 添加友好消息显示区域（图标 + 文字）
- 保留原有 JSON 输出

## Capabilities

### New Capabilities
- `user-friendly-response`: 前端显示友好操作结果，同时保留 JSON

### Modified Capabilities
- `user-enrollment`: 注册结果显示友好消息
- `biometric-verification`: 核验结果显示友好消息

## Impact

- 前端 HTML 和 CSS 修改
- 后端 API 不变