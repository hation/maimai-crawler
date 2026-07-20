# 反爬虫检测方案说明

> 🔒 本爬虫系统集成了多种防止被识别为自动化程序的技术方案，尽可能模拟真实用户行为。

---

## 🛡️ 已实现的反检测措施

### 1. **平滑滚动技术** ✅
- 使用 `requestAnimationFrame` 实现缓动动画
- 模拟人类滚动的加速度曲线（先快后慢）
- 每次滚动速度和距离都随机化（1.5倍窗口高度）
- 滚动持续时间 800-1200ms 随机
- 更自然的滚动动画，避免匀速滚动的"机器感"

### 2. **随机延迟机制** ✅
- 每次操作之间 0.5-2.5 秒的随机延迟
- 滚动完成后等待 1.5-2.5 秒
- 每滚动 5 次额外休息 2-3 秒
- 避免固定频率的"机器感"
- 让页面有足够时间加载内容

### 3. **随机小滚动模拟浏览** ✅
- **20%概率**触发随机小幅度滚动
- 滚动距离 ±150 像素随机
- 模拟人类浏览时的微调和回看
- 让行为模式更随机、更自然
- 不是每次都死板地向下滚动

### 4. **自动点击「查看更多」** ✅
- 每次滚动前自动点击所有可见的「查看更多」
- 平滑滚动到按钮位置，再点击
- 点击后等待 0.8 秒内容加载
- 获取完整的帖子内容，避免截断数据
- 真实用户也会点击「查看更多」看完整内容

### 5. **页面行为多样化** ✅
- 不会快速连续滚动到底部
- 滚动过程中穿插随机停顿
- 偶尔的小幅回滚操作
- 每次滚动都有独立的缓动曲线
- 滚动间隔、滚动距离、滚动次数都是随机的

### 6. **Session 持久化** ✅
- 使用 `--session-name` 而不是 `--session`
- 登录状态自动持久化保存
- 避免每次都从头登录，触发风控
- 模拟真实用户长期使用同一个浏览器的行为

---

## 📋 使用建议

### 最佳实践

1. **不要在短时间内频繁运行**
   - 每天运行1次即可，最多2次
   - 两次运行间隔至少4小时以上

2. **保持浏览器正常状态**
   - 运行时浏览器窗口可见（无需前端操作）
   - 不要同时运行其他自动化工具
   - 保持网络连接稳定

3. **模拟真实用户行为**
   - 运行爬虫前可以手动浏览几个帖子
   - 可以手动刷新页面后再运行
   - 让账号看起来是真人在使用

### 进阶优化（可选）

如果需要进一步降低被检测风险，可以考虑：

1. **使用真实的浏览器Profile**
   ```bash
   agent-browser --profile ~/chrome-profile open "https://maimai.cn"
   ```
   - 可以复用平时使用的 Chrome profile
   - 历史记录、Cookie、扩展都完整保存

2. **添加随机的页面停留时间**
   ```python
   # 在爬虫逻辑中添加更长的随机停顿
   if random.random() < 0.1:
       time.sleep(random.randint(10, 30))
   ```
   - 10%概率触发长停顿（10-30秒）
   - 模拟用户看帖、思考、回复的行为

3. **分散爬取时间**
   - 不要每天固定同一个时间点爬取
   - 可以设置随机的爬取时间（如上午10点到下午6点之间）

---

## 🔍 被检测的风险信号

如果出现以下情况，说明可能被检测到了：

| 信号 | 说明 | 应对措施 |
|------|------|----------|
| 频繁需要重新登录 | 账号被风控 | 暂停1-2天不爬取 |
| 页面加载变慢 | 可能被限速 | 增加延迟时间 |
| 出现验证码 | 触发反爬机制 | 手动验证，暂停爬取 |
| 帖子内容不更新 | 可能返回缓存页面 | 刷新页面重新登录 |

---

## 📊 技术实现细节

### 滚动动画算法

```javascript
// easeOut 缓动曲线：先快后慢
const easeProgress = 1 - Math.pow(1 - progress, 3);

// 平滑滚动到目标位置
const currentScroll = window.pageYOffset;
const targetScroll = currentScroll + window.innerHeight * 1.5;
const distance = targetScroll - currentScroll;
const duration = 800 + Math.random() * 400; // 800-1200ms
const startTime = performance.now();

function scroll() {
  const elapsed = performance.now() - startTime;
  const progress = Math.min(elapsed / duration, 1);
  const easeProgress = 1 - Math.pow(1 - progress, 3);
  window.scrollTo(0, currentScroll + distance * easeProgress);
  if (progress < 1) {
    requestAnimationFrame(scroll);
  }
}
scroll();
```

### 随机行为模拟

```python
# 20%概率触发随机小滚动
if random.random() < 0.2:
    print("  (随机行为) 小幅调整浏览位置...")
    random_small_scroll()

# 小滚动实现
js_code = """
const currentScroll = window.pageYOffset;
const scrollAmount = Math.floor(Math.random() * 300) - 150; // ±150px
window.scrollBy(0, scrollAmount);
"""
execute_js(js_code)
time.sleep(random.uniform(0.5, 1))
```

### 「查看更多」自动点击

```javascript
const buttons = Array.from(document.querySelectorAll('*')).filter(el => 
    el.textContent.trim() === '查看更多' && 
    getComputedStyle(el).display !== 'none'
);

let clicked = 0;
buttons.forEach(btn => {
    try {
        btn.scrollIntoView({behavior: 'smooth', block: 'center'});
        setTimeout(() => btn.click(), 200);
        clicked++;
    } catch(e) {}
});
return clicked;
```

---

## ⚠️ 免责声明

本工具仅供学习和研究使用。请遵守：

- 脉脉网站的 `robots.txt` 规则
- 相关法律法规
- 合理的爬取频率，避免对服务器造成压力
- 不用于商业用途或数据贩卖
- 尊重用户隐私，数据仅限个人分析使用

任何因滥用本工具导致的后果由使用者自行承担。
