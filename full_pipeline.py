#!/usr/bin/env python3
import subprocess
import sys
import os
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def run_command(cmd, description):
    print(f'\n{"=" * 70}')
    print(f'▶ {description}')
    print('=' * 70)
    
    result = subprocess.run(cmd, cwd=PROJECT_DIR)
    
    if result.returncode != 0:
        print(f'❌ {description} 失败，退出码: {result.returncode}')
        return False
    else:
        print(f'✅ {description} 完成')
    return True

def main():
    print('🚀 脉脉爬虫完整工作流')
    print(f'开始时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()
    
    step1_success = run_command(
        [sys.executable, 'advanced_crawler.py'],
        '步骤 1/3: 深度爬虫 - 滚动加载+点击查看更多获取300条完整帖子'
    )
    
    if not step1_success:
        print('\n⚠️  爬取过程遇到问题，尝试继续分析...')
    
    step2_success = run_command(
        [sys.executable, 'hybrid_sentiment.py'],
        '步骤 2/3: 情感分析 - 优化词典和模型'
    )
    
    step3_success = run_command(
        [sys.executable, 'analysis_report.py'],
        '步骤 3/3: 报告生成 - 生成深度分析报告'
    )
    
    has_feishu = os.path.exists(os.path.join(PROJECT_DIR, 'feishu_config.json'))
    if has_feishu:
        step4_success = run_command(
            [sys.executable, 'feishu_notify.py', 'send'],
            '步骤 4/3: 飞书推送 - 发送分析报告到飞书'
        )
    else:
        print('\n💡 提示: 未配置飞书机器人，跳过推送')
        print('   如需配置，请运行: python3 feishu_notify.py config <webhook_url>')
    
    print('\n' + '=' * 70)
    print('🏁 工作流执行完成')
    print('=' * 70)
    print(f'完成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print()
    print('📁 输出文件:')
    print('  - 数据库: data/maimai_posts.db')
    print('  - 分析报告: outputs/maimai_analysis_report_YYYYMMDD.md')
    print('  - 情感词典: outputs/sentiment_dict.json')
    print('  - 模型文件: outputs/sentiment_model.json')
    print()


if __name__ == '__main__':
    main()

