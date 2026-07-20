#!/usr/bin/env python3
import json
import requests
import os
import sqlite3
from datetime import datetime

CONFIG_FILE = 'feishu_config.json'

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None

def save_config(webhook_url):
    config = {'webhook_url': webhook_url}
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config, f, ensure_ascii=False, indent=2)
    print(f'✅ 配置已保存到 {CONFIG_FILE}')

def send_feishu_message(title, content, webhook_url=None):
    if not webhook_url:
        config = load_config()
        if not config or 'webhook_url' not in config:
            print('❌ 请先配置飞书 webhook')
            print('   运行: python3 feishu_notify.py config <你的webhook_url>')
            return False
        webhook_url = config['webhook_url']
    
    data = {
        'msg_type': 'interactive',
        'card': {
            'config': {
                'wide_screen_mode': True
            },
            'header': {
                'template': 'blue',
                'title': {
                    'content': title,
                    'tag': 'plain_text'
                }
            },
            'elements': [
                {
                    'tag': 'markdown',
                    'content': content
                }
            ]
        }
    }
    
    try:
        response = requests.post(webhook_url, json=data, timeout=10)
        result = response.json()
        if result.get('code') == 0:
            print('✅ 飞书消息发送成功')
            return True
        else:
            print(f'❌ 飞书消息发送失败: {result}')
            return False
    except Exception as e:
        print(f'❌ 发送异常: {e}')
        return False

def analyze_posts_and_send():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'maimai_posts.db')
    if not os.path.exists(db_path):
        print('❌ 数据库不存在，请先爬取帖子')
        return False
    
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    c.execute('SELECT COUNT(*) FROM posts WHERE crawl_date = ?', (today,))
    today_count = c.fetchone()[0]
    
    c.execute('SELECT COUNT(*) FROM posts')
    total_count = c.fetchone()[0]
    
    c.execute('SELECT SUM(likes), SUM(comments) FROM posts WHERE crawl_date = ?', (today,))
    likes_sum, comments_sum = c.fetchone()
    
    c.execute('SELECT author, author_title, content, likes, comments FROM posts WHERE crawl_date = ? ORDER BY (likes + comments) DESC LIMIT 5', (today,))
    top_posts = c.fetchall()
    
    conn.close()
    
    title = f'📊 脉脉社区每日分析报告 - {today}'
    
    content = f'''
**📈 今日数据概览**
- 新增帖子: **{today_count}** 条
- 数据库总计: **{total_count}** 条
- 总点赞数: **{likes_sum or 0}** 次
- 总评论数: **{comments_sum or 0}** 次

---

**🔥 热门话题 TOP5**
'''
    
    for i, (author, title, post_content, likes, comments) in enumerate(top_posts, 1):
        content_preview = post_content[:80].replace('\n', ' ') if post_content else ''
        content += f'''
**{i}. {author}** (👍 {likes or 0} 💬 {comments or 0})
> {content_preview}...
'''
    
    content += f'''
---

**💡 提示**
完整分析报告已生成，请查看 outputs 目录。
'''
    
    print('=' * 70)
    print(title)
    print('=' * 70)
    print(content)
    print('=' * 70)
    
    return send_feishu_message(title, content)

def test_message():
    title = '🧪 脉脉爬虫 - 测试消息'
    content = '''
**✅ 飞书推送配置成功！**

这是一条测试消息，说明你的飞书机器人配置正确。

后续每天爬虫运行后，会自动推送分析报告到这里。
'''
    print('发送测试消息...')
    return send_feishu_message(title, content)

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) >= 2:
        command = sys.argv[1]
        
        if command == 'config' and len(sys.argv) >= 3:
            webhook_url = sys.argv[2]
            save_config(webhook_url)
            print('✅ 配置已保存，正在发送测试消息...')
            test_message()
        
        elif command == 'test':
            test_message()
        
        elif command == 'send':
            analyze_posts_and_send()
        
        else:
            print('使用方法:')
            print('  python3 feishu_notify.py config <webhook_url>  # 配置飞书机器人')
            print('  python3 feishu_notify.py test                    # 发送测试消息')
            print('  python3 feishu_notify.py send                    # 分析并发送今日报告')
    else:
        print('使用方法:')
        print('  python3 feishu_notify.py config <webhook_url>  # 配置飞书机器人')
        print('  python3 feishu_notify.py test                    # 发送测试消息')
        print('  python3 feishu_notify.py send                    # 分析并发送今日报告')
