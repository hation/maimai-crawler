# 旧版本代码归档

> 归档时间: 2026-07-20

## 当前在用文件（保留在根目录）
| 文件 | 说明 |
|------|------|
| `advanced_crawler.py` | ✅ 当前使用的爬虫（已修复 PATH 问题）
| `session_manager.py` | ✅ 当前使用的会话管理（已修复 --session-name）
| `hybrid_sentiment.py` | ✅ 混合情感分析
| `analysis_report.py` | ✅ 完整报告生成
| `feishu_notify.py` | ✅ 飞书推送
| `full_pipeline.py` | ✅ 完整工作流（已修复入口）
| `data/` | 数据库
| `outputs/` | 输出文件
| `logs/` | 日志文件
| `README.md` | 项目文档
| `ANTI_DETECT.md` | 反检测说明

---

## 归档目录

### `archive/old_crawlers/` - 旧版本爬虫
| 文件 | 说明 |
|------|------|
| `anti_detect_crawler.py` | 旧版反检测爬虫
| `cron_manager.py` | 旧版定时任务管理
| `scheduled_crawl.py` | 旧版定时爬虫
| `run_crawler.py` | 旧版运行脚本
| `run_daily.sh` | 旧版 shell 脚本

### `archive/temp_files/` - 临时文件
| 文件 | 说明 |
|------|------|
| `main.py` | 临时整合脚本
| `generate_main.py` | 临时生成脚本
| `test_main_report.py` | 临时测试脚本
| `maimai_login.png` | 临时登录截图

### `archive/cache/` - 缓存文件
| 文件 | 说明 |
|------|------|
| `__pycache__/` | Python 编译缓存
| `session/` | 旧版会话文件
| `maimai_posts.db` | 旧版数据库（已移至 `data/`）

### `archive/` - 根目录旧文件
| 文件 | 说明 |
|------|------|
| `analyze_posts.py` | 旧版分析脚本
| `daily_crawler.py` | 旧版日更爬虫
| `deep_analysis.py` | 旧版深度分析
| `extract_and_analyze.py` | 旧版提取分析
| `extract_posts.py` | 旧版提取
| `load_more.py` | 旧版加载更多
| `scrape_maimai.py` | 旧版爬取
| `sentiment_optimizer.py` | 旧版情感优化
| `setup_cookies.js` | 旧版 cookie 脚本
| `view_db.py` | 旧版数据库查看
| `view_latest.py` | 旧版最新查看
| `stats.py` | 旧版统计脚本
| 其他文件 | 旧版测试和临时文件
