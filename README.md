# 脉脉社区爬虫与情感分析系统

> 🔄 基于反检测爬虫技术 + 混合情感分析 + 飞书推送的脉脉社区数据洞察系统

## ✨ 项目特点

| 特性 | 说明 |
|------|------|
| 🕵️ **反检测爬虫** | 平滑滚动 + 随机行为模拟真实用户 |
| 🧠 **混合情感分析** | 规则(60%) + 朴素贝叶斯(40%) 加权投票 |
| 📈 **自学习机制** | 自动发现新词，词典和模型持续优化 |
| 📊 **7大维度分析** | 情感、行业、话题、画像、洞察等 |
| 🚀 **一键完整流程** | full_pipeline.py - 爬取+分析+报告+推送 |
| 📁 **规范化目录** | 代码、数据、输出、归档分离管理 |
| 📤 **飞书推送** | 自动发送分析报告到飞书群 |

---

## 📁 目录结构

```
maimai/
├── README.md                    # 本文档
├── ANTI_DETECT.md              # 反爬虫技术方案详解
│
├── session_manager.py          # 🔐 会话管理（登录状态保存）
├── advanced_crawler.py         # 🕷️ 反检测爬虫（主爬取程序）
├── hybrid_sentiment.py        # 🧠 混合情感分析引擎
├── analysis_report.py         # 📊 深度分析报告生成器
├── feishu_notify.py           # 📤 飞书推送集成
├── full_pipeline.py           # 🚀 一键完整流程（推荐）
│
├── data/                      # 📊 数据目录
│   └── maimai_posts.db       # SQLite 数据库
│
├── outputs/                   # 📤 统一输出目录
│   ├── maimai_analysis_report_YYYYMMDD.md  # 分析报告
│   ├── sentiment_dict.json    # 可扩展情感词典
│   └── sentiment_model.json   # 朴素贝叶斯模型参数
│
├── logs/                      # 📝 运行日志目录
│   └── crawl_YYYYMMDD.log    # 每日爬取日志
│
└── archive/                   # 📦 历史版本归档（旧代码）
```

---

## 🔑 第一步：登录脉脉

由于脉脉需要登录才能查看内容，首次使用前需要完成登录：

```bash
python3 session_manager.py
```

按照提示：
1. 按回车键打开浏览器
2. 在浏览器中完成脉脉登录（手机号/密码/验证码）
3. 确认能看到社区帖子内容
4. 回到终端按回车键确认

✅ 会话会自动保存，后续运行无需重新登录！

---

## 🚀 快速开始（推荐）

### 前置条件

- Python 3.8+
- `agent-browser` 已安装并可用（通过 `npm i -g agent-browser`）
- Chrome/Chromium 浏览器
- ✅ 已完成登录（见上一步）

### ⚡️ 一键完整流程（最简单）

```bash
# 完整流程：爬取300条帖子 → 情感分析 → 生成报告 → 飞书推送
python3 full_pipeline.py
```

---

## 📤 配置飞书推送（可选）

首次使用需要配置 Webhook 地址：

```bash
python3 feishu_notify.py config "https://open.feishu.cn/open-apis/bot/v2/hook/xxx..."
```

配置后，每次运行 `full_pipeline.py` 都会自动推送分析报告到飞书！

手动推送测试：
```bash
python3 feishu_notify.py send
```

---

## 🔄 分步详细说明

### 1. 反检测爬取300条帖子

```bash
python3 advanced_crawler.py
```

自动点击"查看更多"获取完整内容，支持：
- 平滑滚动加载
- 随机行为模拟
- 自动去重
- 智能等待内容加载

### 2. 情感分析（可选，自动优化）

```bash
python3 hybrid_sentiment.py
```

自动：
- 从高置信度样本中发现新词
- 优化情感词典
- 重新训练朴素贝叶斯模型

### 3. 生成分析报告

```bash
python3 analysis_report.py
```

生成完整的7大维度分析报告到 `outputs/maimai_analysis_report_YYYYMMDD.md`

### 4. 飞书推送（可选）

```bash
python3 feishu_notify.py send
```

---

## 📊 查看结果

```bash
# 查看最新分析报告
ls -lt outputs/ | head -10
cat outputs/maimai_analysis_report_$(date +%Y%m%d).md
```

---

## 🛠️ 核心模块详解

### 1. 反检测爬虫引擎 (`advanced_crawler.py`)

**技术特点：**

- ✅ **大跨度平滑滚动** - 模拟人类浏览的加速度曲线
- ✅ **随机小幅度滚动** - 20%概率触发，模拟翻页和回看行为
- ✅ **1.5-2.5秒随机等待** - 避免固定频率检测
- ✅ **自动点击「查看更多」** - 获取完整内容
- ✅ **自动去重** - 基于内容哈希，重复帖子不计入数量
- ✅ **智能目标计数** - 直到真正获取300条新内容才停止

**爬取流程：**
```
打开脉脉社区 → 点击查看更多 → 提取帖子 → 
去重保存 → 平滑滚动加载 → 随机行为 → 
重复直到达到目标数量 → 输出到 data/maimai_posts.db
```

### 2. 混合情感分析引擎 (`hybrid_sentiment.py`)

**双层架构：**

```
┌─────────────────────────────────────────┐
│   L1: 规则层 (60% 权重)                 │
│   └─ 情感词典: 正面76 + 负面71 = 147词  │
│   └─ 词频匹配 + 置信度计算               │
├─────────────────────────────────────────┤
│   L2: ML层 (40% 权重)                   │
│   └─ 朴素贝叶斯分类器 (词汇量2647个)     │
│   └─ 处理新词、委婉表达、上下文语义      │
├─────────────────────────────────────────┤
│   集成层: 加权投票                      │
└─────────────────────────────────────────┘
```

**自学习机制：**
1. 从高置信度样本中统计词频
2. 出现≥5次 + 倾向≥85% = 自动加入词典
3. 定期重新训练模型，适应话题变化

### 3. 深度分析报告生成器 (`analysis_report.py`)

**7大分析维度：**

| 维度 | 说明 |
|------|------|
| 📊 **情感倾向分析** | 正面/中性/负面分布 + 高互动帖子分析 |
| 🏢 **行业分布分析** | 互联网、AI、科技硬件等7大行业热度 |
| 🔥 **核心话题聚类** | 12个话题类别的热度排名 |
| 👥 **作者画像分析** | 工作年限分布统计 |
| 🔍 **新词发现** | 高频情感词统计 |
| 💡 **洞察与建议** | 基于数据的趋势洞察和求职建议 |
| 📝 **系统说明** | 技术架构、自学习机制详解 |

### 4. 飞书推送集成 (`feishu_notify.py`)

**功能：**
- 自动发送每日分析报告
- 支持配置和保存 Webhook
- 发送失败时有友好提示

---

## 📊 数据库结构

### posts 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键自增 |
| post_id | TEXT | 内容哈希（用于去重） |
| author | TEXT | 作者用户名 |
| author_title | TEXT | 作者头衔/公司 |
| content | TEXT | 帖子内容 |
| post_time | TEXT | 发布时间 |
| likes | INTEGER | 点赞数 |
| comments | INTEGER | 评论数 |
| shares | INTEGER | 分享数 |
| crawl_date | TEXT | 爬取日期 |
| created_at | TIMESTAMP | 记录创建时间 |

### crawl_log 表

| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER | 主键自增 |
| crawl_date | TEXT | 爬取日期 |
| crawl_time | TEXT | 爬取时间 |
| total_posts | INTEGER | 总爬取条数 |
| new_posts | INTEGER | 新增加条数 |
| status | TEXT | 状态 |
| error_message | TEXT | 错误信息（可选） |

---

## 🎯 典型使用场景

### 场景1：每日职场趋势监测（推荐）
```bash
# 一键完整流程
python3 full_pipeline.py
```

### 场景2：特定事件前后对比
```bash
# 事件前基准线
python3 advanced_crawler.py
python3 hybrid_sentiment.py
python3 analysis_report.py

# ... 事件发生后 ...

python3 advanced_crawler.py
python3 hybrid_sentiment.py
python3 analysis_report.py
# 对比两次报告中负面情绪占比、裁员话题热度变化
```

---

## 🔐 会话管理

### 会话检查
```bash
# 检查当前登录状态
python3 session_manager.py check

# 重新登录（会话过期时）
python3 session_manager.py

# 关闭当前浏览器会话
python3 session_manager.py close
```

### 会话持久化
- 登录状态会自动保存在浏览器中
- 使用 `--session-name` 而不是 `--session`，支持持久化
- 无需重复登录，除非会话过期
- 建议每月重新登录一次，确保会话有效

---

## ⚠️ 注意事项

### 使用限制
1. **仅供学习研究使用**，请勿用于商业用途
2. **遵守网站规则**，合理控制爬取频率（建议每天1次）
3. **尊重用户隐私**，数据仅限个人分析使用

### 登录问题处理
如果爬取失败，请按以下步骤排查：
1. **检查登录状态**：运行 `python3 session_manager.py check`
2. **重新登录**：运行 `python3 session_manager.py` 重新登录
3. **手动测试**：单独运行 `python3 advanced_crawler.py` 测试
4. **查看日志**：查看完整错误信息

### 被封风险提示
如果出现以下情况，请暂停使用：
- 需要频繁重新登录
- 页面加载速度明显变慢
- 出现验证码或人机验证

### 数据质量说明
- 情感分析为**辅助参考**，准确率约80%左右
- 话题聚类基于关键词匹配，可能存在部分误差
- 建议结合人工阅读，综合判断趋势

---

## 🔧 技术栈

| 技术 | 用途 |
|------|------|
| Python 3 | 核心开发语言 |
| agent-browser | 浏览器自动化（通过 npm 安装） |
| SQLite | 数据存储 |
| jieba | 中文分词 |
| 朴素贝叶斯 | 机器学习情感分类 |
| Markdown | 报告输出格式 |
| 飞书 Webhook | 消息推送 |

---

## 📝 更新日志

### v1.2.0 (2026-07-20)
- ✅ 新增完整工作流 `full_pipeline.py` - 一键爬取+分析+报告+推送
- ✅ 新增飞书推送模块 `feishu_notify.py` - 支持自动推送
- ✅ 优化爬虫 `advanced_crawler.py` - 添加「查看更多」自动点击
- ✅ 完善反检测策略 - 增加随机小滚动（20%概率）
- ✅ 会话持久化 - 使用 `--session-name` 代替 `--session`
- ✅ 项目目录清理 - 旧代码归档到 `archive/` 目录
- ✅ 添加 `.gitignore` - 忽略数据、日志、输出等敏感文件

### v1.1.0 (2026-07-12)
- ✅ 新增会话管理系统（session_manager.py）
- ✅ 支持登录状态持久化，无需重复登录
- ✅ 规范化目录结构
- ✅ 新增爬取日志记录功能

### v1.0.0 (2026-07-12)
- ✅ 初始版本发布
- ✅ 反检测爬虫引擎
- ✅ 混合情感分析系统（规则 + 朴素贝叶斯）
- ✅ 自学习机制
- ✅ 7大维度分析报告

---

## 🤝 贡献说明

本项目仅供学习研究，欢迎提交 Issue 和 PR 改进功能。

---

## 📄 许可证

MIT License - 详见项目根目录

---

> 💡 **提示：** 反检测技术细节请参考 `ANTI_DETECT.md`，包含完整的原理说明和实现细节。
