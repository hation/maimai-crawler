#!/usr/bin/env python3
import subprocess
import sys
import os

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    crawler_script = os.path.join(script_dir, 'anti_detect_crawler.py')
    
    print('=' * 60)
    print('启动脉脉爬虫 (反检测版)...')
    print('=' * 60)
    print('确保浏览器已打开脉脉社区页面并登录！')
    print()
    
    result = subprocess.run(
        ['python3', crawler_script],
        cwd=script_dir
    )
    
    if result.returncode == 0:
        print('\n爬取完成！运行 python3 stats.py 查看统计')
    else:
        print('\n爬取失败，请检查浏览器状态')

if __name__ == '__main__':
    main()
