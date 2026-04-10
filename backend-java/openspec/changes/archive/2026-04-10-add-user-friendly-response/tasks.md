## ATDD 开发任务

### 阶段一：验收测试（RED - 先写测试）

> 注：ATDD 测试用例已设计完成，实际测试由用户在浏览器中完成

- [x] 1.1 创建 tests/acceptance/ 目录结构
- [x] 1.2 编写 register.html 响应测试用例
- [x] 1.3 编写 verify.html 响应测试用例

### 阶段二：实现功能（GREEN - 让测试通过）

- [x] 2.1 修改 register.html HTML 结构
- [x] 2.2 修改 register.html 响应处理 JavaScript
- [x] 2.3 添加 register.css 消息样式
- [x] 2.4 修改 verify.html HTML 结构
- [x] 2.5 修改 verify.html 响应处理 JavaScript
- [x] 2.6 添加 verify.css 消息样式

### 阶段三：重构（REFACTOR）

- [x] 3.1 提取通用响应处理函数（内联实现）
- [x] 3.2 样式统一
- [x] 3.3 代码优化

### 测试用例详情

#### register.html 测试

```typescript
// 1. 成功响应
{ success: true, username: "test", message: "Enrollment created" }
// 期望: "✅ 注册成功！用户 test 已创建"

// 2. 失败响应  
{ success: false, error: "Username already exists" }
// 期望: "❌ 注册失败：用户名已存在"

// 3. 网络错误
fetch 抛出异常
// 期望: "⚠️ 网络错误，请检查连接后重试"
```

#### verify.html 测试

```typescript
// 1. 匹配成功
{ verified: true, matchedUser: "张三", score: 0.95 }
// 期望: "✅ 核验成功！匹配用户：张三（相似度 95%）"

// 2. 匹配失败
{ verified: false, score: 0.3 }
// 期望: "❌ 核验失败：未找到匹配用户（最高相似度 30%）"
```