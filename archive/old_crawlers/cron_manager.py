#!/usr/bin/env python3
import os
import sys
import subprocess
from datetime import datetime

PLIST_NAME = 'com.maimai.crawler.plist'
LAUNCH_DIR = os.path.expanduser('~/Library/LaunchAgents')
PLIST_PATH = os.path.join(LAUNCH_DIR, PLIST_NAME)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

def generate_plist(hour=17, minute=0):
    script_path = os.path.join(PROJECT_DIR, 'run_daily.sh')
    log_dir = os.path.join(PROJECT_DIR, 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    plist_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.maimai.crawler</string>
    
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>{script_path}</string>
    </array>
    
    <key>WorkingDirectory</key>
    <string>{PROJECT_DIR}</string>
    
    <key>StartCalendarInterval</key>
    <dict>
        <key>Hour</key>
        <integer>{hour}</integer>
        <key>Minute</key>
        <integer>{minute}</integer>
    </dict>
    
    <key>StandardOutPath</key>
    <string>{os.path.join(log_dir, 'cron_stdout.log')}</string>
    
    <key>StandardErrorPath</key>
    <string>{os.path.join(log_dir, 'cron_stderr.log')}</string>
    
    <key>RunAtLoad</key>
    <false/>
    
    <key>KeepAlive</key>
    <false/>
</dict>
</plist>
'''
    return plist_content

def install_scheduler(hour=17, minute=0):
    print('=' * 60)
    print('🔧 安装脉脉定时爬虫任务')
    print('=' * 60)
    
    os.makedirs(LAUNCH_DIR, exist_ok=True)
    
    print(f'\n📝 生成配置文件...')
    plist_content = generate_plist(hour, minute)
    
    with open(PLIST_PATH, 'w', encoding='utf-8') as f:
        f.write(plist_content)
    
    print(f'✅ 配置文件已生成: {PLIST_PATH}')
    print(f'   执行时间: 每天 {hour:02d}:{minute:02d}')
    
    print(f'\n🔌 加载定时任务...')
    
    subprocess.run(['launchctl', 'unload', PLIST_PATH], capture_output=True)
    result = subprocess.run(['launchctl', 'load', PLIST_PATH], capture_output=True)
    
    if result.returncode == 0:
        print('✅ 定时任务已加载成功！')
    else:
        print('❌ 加载失败，请检查权限')
        print(f'错误信息: {result.stderr.decode()}')
        return False
    
    print(f'\n📋 验证任务状态...')
    result = subprocess.run(['launchctl', 'list'], capture_output=True, text=True)
    if 'com.maimai.crawler' in result.stdout:
        print('✅ 任务已在 launchd 中注册')
    else:
        print('⚠️  未找到任务，可能加载失败')
        return False
    
    print(f'\n' + '=' * 60)
    print('🎉 定时爬虫安装完成！')
    print('=' * 60)
    print(f'\n📅 执行时间: 每天 {hour:02d}:{minute:02d}')
    print(f'📂 工作目录: {PROJECT_DIR}')
    print(f'📝 执行脚本: {os.path.join(PROJECT_DIR, "run_daily.sh")}')
    print(f'📊 输出日志: {os.path.join(PROJECT_DIR, "logs")}/')
    print(f'\n💡 常用命令:')
    print(f'  python3 cron_manager.py status  - 查看任务状态')
    print(f'  python3 cron_manager.py run     - 立即执行一次测试')
    print(f'  python3 cron_manager.py logs    - 查看最新日志')
    
    return True

def uninstall_scheduler():
    print('=' * 60)
    print('🗑️  卸载脉脉定时爬虫任务')
    print('=' * 60)
    
    if not os.path.exists(PLIST_PATH):
        print('❌ 未找到配置文件，任务可能未安装')
        return False
    
    print(f'\n🔌 卸载定时任务...')
    result = subprocess.run(['launchctl', 'unload', PLIST_PATH], capture_output=True)
    
    if result.returncode == 0:
        print('✅ 定时任务已卸载')
    else:
        print('⚠️  卸载过程出现警告')
    
    print(f'\n🗑️  删除配置文件...')
    os.remove(PLIST_PATH)
    print('✅ 配置文件已删除')
    
    print(f'\n✅ 卸载完成！')
    return True

def check_status():
    print('=' * 60)
    print('📋 定时爬虫任务状态')
    print('=' * 60)
    
    result = subprocess.run(['launchctl', 'list'], capture_output=True, text=True)
    is_loaded = 'com.maimai.crawler' in result.stdout
    
    print(f'\n任务状态:')
    print(f'  ✅ 已加载' if is_loaded else f'  ❌ 未加载')
    
    if os.path.exists(PLIST_PATH):
        print(f'  ✅ 配置文件存在')
        
        import plistlib
        with open(PLIST_PATH, 'rb') as f:
            plist = plistlib.load(f)
            interval = plist.get('StartCalendarInterval', {})
            hour = interval.get('Hour', 17)
            minute = interval.get('Minute', 0)
            print(f'  🕐 执行时间: 每天 {hour:02d}:{minute:02d}')
    else:
        print(f'  ❌ 配置文件不存在')
    
    log_dir = os.path.join(PROJECT_DIR, 'logs')
    if os.path.exists(log_dir):
        log_files = sorted([f for f in os.listdir(log_dir) if f.startswith('crawl_') and f.endswith('.log')])
        if log_files:
            print(f'\n最近爬取日志:')
            for log_file in log_files[-5:]:
                log_path = os.path.join(log_dir, log_file)
                size = os.path.getsize(log_path)
                print(f'  📄 {log_file} ({size} 字节)')
        else:
            print(f'\n暂无爬取日志')
    else:
        print(f'\n日志目录不存在')
    
    db_path = os.path.join(PROJECT_DIR, 'data', 'maimai_posts.db')
    if os.path.exists(db_path):
        import sqlite3
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM posts')
        total = c.fetchone()[0]
        c.execute('SELECT COUNT(*) FROM crawl_log WHERE status = "SUCCESS"')
        success_count = c.fetchone()[0]
        conn.close()
        print(f'\n数据库统计:')
        print(f'  📊 总帖子数: {total} 条')
        print(f'  ✅ 成功爬取次数: {success_count} 次')

def run_now():
    print('=' * 60)
    print('🚀 立即执行一次爬取任务')
    print('=' * 60)
    
    script_path = os.path.join(PROJECT_DIR, 'run_daily.sh')
    result = subprocess.run(['/bin/bash', script_path], cwd=PROJECT_DIR)
    
    return result.returncode == 0

def show_logs(lines=50):
    log_dir = os.path.join(PROJECT_DIR, 'logs')
    log_files = sorted([f for f in os.listdir(log_dir) if f.startswith('crawl_') and f.endswith('.log')])
    
    if not log_files:
        print('❌ 未找到日志文件')
        return
    
    latest_log = log_files[-1]
    log_path = os.path.join(log_dir, latest_log)
    
    print('=' * 60)
    print(f'📄 最新日志: {latest_log} (最近 {lines} 行)')
    print('=' * 60)
    
    with open(log_path, 'r', encoding='utf-8') as f:
        all_lines = f.readlines()
        for line in all_lines[-lines:]:
            print(line.rstrip())

def show_help():
    print('=' * 60)
    print('🔧 脉脉定时爬虫任务管理工具')
    print('=' * 60)
    print('')
    print('使用方法:')
    print('  python3 cron_manager.py install [HH:MM]  - 安装定时任务')
    print('  python3 cron_manager.py uninstall          - 卸载定时任务')
    print('  python3 cron_manager.py status             - 查看任务状态')
    print('  python3 cron_manager.py run                - 立即执行一次')
    print('  python3 cron_manager.py logs [行数]        - 查看最新日志')
    print('  python3 cron_manager.py help               - 显示帮助信息')
    print('')
    print('示例:')
    print('  python3 cron_manager.py install            - 默认每天 17:00 执行')
    print('  python3 cron_manager.py install 18:30      - 每天 18:30 执行')
    print('  python3 cron_manager.py logs 100           - 查看最近100行日志')
    print('')

if __name__ == '__main__':
    if len(sys.argv) < 2:
        show_help()
        sys.exit(1)
    
    command = sys.argv[1].lower()
    
    if command == 'install':
        hour = 17
        minute = 0
        if len(sys.argv) >= 3:
            time_str = sys.argv[2]
            try:
                parts = time_str.split(':')
                hour = int(parts[0])
                minute = int(parts[1]) if len(parts) > 1 else 0
            except:
                print(f'❌ 时间格式错误: {time_str}，请使用 HH:MM 格式')
                sys.exit(1)
        install_scheduler(hour, minute)
    
    elif command == 'uninstall':
        uninstall_scheduler()
    
    elif command == 'status':
        check_status()
    
    elif command == 'run':
        run_now()
    
    elif command == 'logs':
        lines = 50
        if len(sys.argv) >= 3:
            lines = int(sys.argv[2])
        show_logs(lines)
    
    elif command == 'help':
        show_help()
    
    else:
        print(f'❌ 未知命令: {command}')
        show_help()
        sys.exit(1)
