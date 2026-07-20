#!/bin/bash
# 脉脉每日爬虫执行脚本

cd "$(dirname "$0")"

echo "=========================================="
echo "脉脉每日爬虫 - $(date +"%Y-%m-%d %H:%M:%S")"
echo "=========================================="

# 1. 爬取数据
echo ""
echo "[1/3] 🕷️  开始爬取脉脉社区数据..."
python3 scheduled_crawl.py

if [ $? -ne 0 ]; then
    echo "❌ 爬取失败，跳过后续步骤"
    exit 1
fi

# 2. 优化情感词典和模型
echo ""
echo "[2/3] 🧠  优化情感分析模型..."
python3 hybrid_sentiment.py

# 3. 生成分析报告
echo ""
echo "[3/3] 📊  生成深度分析报告..."
python3 analysis_report.py

echo ""
echo "=========================================="
echo "✅ 每日任务完成！"
echo "报告路径: outputs/maimai_analysis_report_$(date +"%Y%m%d").md"
echo "日志路径: logs/crawl_$(date +"%Y%m%d").log"
echo "=========================================="
