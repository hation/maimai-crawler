#!/usr/bin/env python3
import subprocess
import json
import os
import sys
from datetime import datetime

# 确保 agent-browser 在 PATH 中（支持 nvm 安装）
NVM_BIN = os.path.expanduser('~/.nvm/versions/node/v25.8.0/bin')
if NVM_BIN not in os.environ.get('PATH', ''):
    os.environ['PATH'] = NVM_BIN + os.pathsep + os.environ.get('PATH', '')

SESSION_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'session')
SESSION_FILE = os.path.join(SESSION_DIR, 'maimai_session.json')
SESSION_NAME = 'maimai_autocrawl'

def init_session_dir():
    os.makedirs(SESSION_DIR, exist_ok=True)
    print(f'✅ Session 目录: {SESSION_DIR}')

def check_login_status():
    print('🔍 检查当前登录状态...')
    
    try:
        result = subprocess.run(
            ['agent-browser', '--session-name', SESSION_NAME, 'get', 'url'],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_url = result.stdout.strip()
        
        if 'maimai.cn' in current_url and 'login' not in current_url.lower():
            print('  ✅ 已登录，会话有效')
            return True
        else:
            print('  ⚠️ 未登录或会话已过期')
            return False
    except Exception as e:
        print(f'  ❌ 检查失败: {e}')
        return False

def manual_login():
    print('\n' + '=' * 60)
    print('🚀 启动脉脉手动登录流程')
    print('=' * 60)
    print('\n📌 操作步骤:')
    print('  1. 即将打开脉脉网站')
    print('  2. 请在浏览器中完成登录')
    print('  3. 登录成功后，保持浏览器打开状态')
    print('  4. 按回车键确认登录完成')
    print('\n' + '=' * 60)
    
    input('\n按回车键开始登录流程...')
    
    print('\n正在打开脉脉社区页面...')
    subprocess.run([
        'agent-browser', '--session-name', SESSION_NAME,
        'open', 'https://maimai.cn/community/home/recommended'
    ], capture_output=True)
    
    print('\n' + '=' * 60)
    print('✅ 浏览器已打开')
    print('=' * 60)
    print('\n📝 请在浏览器中:')
    print('  1. 完成脉脉登录（手机号/密码/验证码等）')
    print('  2. 确认能看到社区帖子内容')
    print('  3. 登录成功后，回到这里按回车键')
    print('\n' + '=' * 60)
    
    input('\n登录完成后按回车键继续...')
    
    print('\n✅ 登录流程完成！会话已自动保存')
    print('   下次运行会自动复用此登录状态')
    
    save_session_info()

def save_session_info():
    session_info = {
        'session_name': SESSION_NAME,
        'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'note': '脉脉自动爬虫会话，请保持登录状态'
    }
    with open(SESSION_FILE, 'w', encoding='utf-8') as f:
        json.dump(session_info, f, ensure_ascii=False, indent=2)

def close_session():
    print('🔌 关闭当前浏览器会话...')
    subprocess.run(['agent-browser', '--session-name', SESSION_NAME, 'close'],
                  capture_output=True)
    print('✅ 会话已关闭')

def get_session_name():
    return SESSION_NAME

if __name__ == '__main__':
    init_session_dir()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'close':
        close_session()
    elif len(sys.argv) > 1 and sys.argv[1] == 'check':
        check_login_status()
    else:
        if not check_login_status():
            manual_login()
        else:
            print('✅ 会话已登录，可以开始爬取')
