## ATDD 开发：用户友好响应消息

### 第一步：写验收测试（测试先行）

#### 1.1 register.html 验收测试

```typescript
// tests/acceptance/register-response.spec.ts
describe('注册页面响应处理', () => {
  it('注册成功时显示成功消息', async () => {
    // 给定：用户提交注册
    // 当：后端返回成功
    // 那么：显示 "✅ 注册成功！用户名已创建"
    // 且：JSON 输出保留在下方
  });

  it('注册失败时显示失败消息', async () => {
    // 给定：用户提交注册
    // 当：后端返回错误（如用户名已存在）
    // 那么：显示 "❌ 注册失败：用户名已存在"
    // 且：JSON 输出保留在下方
  });

  it('网络错误时显示友好提示', async () => {
    // 给定：用户提交注册
    // 当：网络请求失败
    // 那么：显示 "⚠️ 网络错误，请检查连接后重试"
  });
});
```

#### 1.2 verify.html 验收测试

```typescript
// tests/acceptance/verify-response.spec.ts
describe('核验页面响应处理', () => {
  it('核验成功时显示匹配结果', async () => {
    // 给定：用户提交核验
    // 当：后端返回匹配成功
    // 那么：显示 "✅ 核验成功！匹配用户：xxx（相似度 95%）"
  });

  it('核验失败时显示不匹配', async () => {
    // 给定：用户提交核验
    // 当：后端返回无匹配
    // 那么：显示 "❌ 核验失败：未找到匹配用户"
  });
});
```

---

### 第二步：实现功能（让测试通过）

#### 2.1 HTML 结构改造

```html
<!-- 在输出区域增加消息显示 -->
<div id="out" class="output">
  <div id="message" class="message"></div>
  <pre id="json-output"></pre>
</div>
```

#### 2.2 CSS 样式

```css
.message {
  padding: 1rem;
  border-radius: 8px;
  margin-bottom: 0.5rem;
  font-weight: 500;
}
.message.success {
  background: #d1fae5;
  color: #065f46;
  border-left: 4px solid #10b981;
}
.message.error {
  background: #fee2e2;
  color: #991b1b;
  border-left: 4px solid #ef4444;
}
.message.warning {
  background: #fef3c7;
  color: #92400e;
  border-left: 4px solid #f59e0b;
}
#json-output {
  font-size: 0.75rem;
  color: #64748b;
}
```

#### 2.3 JavaScript 响应处理

```javascript
// 处理响应并显示友好消息
async function handleResponse(response, isEnrollment = true) {
  const j = await response.json();
  const messageEl = document.getElementById('message');
  const jsonEl = document.getElementById('json-output');
  
  // 判断成功/失败
  if (j.success || j.match) {
    // 成功
    const successMsg = isEnrollment 
      ? `✅ 注册成功！用户 "${j.username || j.user?.username}" 已创建`
      : `✅ 核验成功！匹配用户：${j.matchedUser}（相似度 ${j.score}%）`;
    messageEl.innerHTML = successMsg;
    messageEl.className = 'message success';
  } else {
    // 失败
    const errorMsg = isEnrollment
      ? `❌ 注册失败：${j.error || '未知错误'}`
      : `❌ 核验失败：${j.error || '未找到匹配用户'}`;
    messageEl.innerHTML = errorMsg;
    messageEl.className = 'message error';
  }
  
  // 保留 JSON 输出
  jsonEl.textContent = JSON.stringify(j, null, 2);
}
```

---

### 第三步：重构

- 提取通用响应处理函数
- 统一消息格式
- 添加动画效果

---

### 关键设计决策

1. **消息格式**: 图标 + 文字 + 原因
2. **颜色编码**: 绿色=成功，红色=失败，黄色=警告
3. **JSON 保留**: 始终显示在消息下方
4. **兼容性**: 网络错误时优雅降级