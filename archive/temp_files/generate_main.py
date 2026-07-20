
#!/usr/bin/env python3
# 生成 main.py 文件
content = '''#!/usr/bin/env python3
import subprocess
import base64
import json
import sqlite3
import time
import random
import os
import sys
from datetime import datetime
from hybrid_sentiment import HybridSentimentAnalyzer
from feishu_notify import send_to_feishu
import analysis_report

SESSION_NAME = 'maimai_autocrawl'
TARGET_COUNT = 300

def execute_js(js_code, timeout=60):
    encoded = base64.b64encode(js_code.encode()).decode()
    result = subprocess.run(
        ['agent-browser', '--session', SESSION_NAME, 'eval', '-b', encoded],
        capture_output=True,
        text=True,
        timeout=timeout
    )
    output = result.stdout.strip()
    try:
        if output.startswith('"') and output.endswith('"'):
            output = json.loads(output)
        return output
    except:
        return output

def check_login():
    try:
        result = subprocess.run(
            ['agent-browser', '--session', SESSION_NAME, 'get', 'url'],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_url = result.stdout.strip()
        return 'maimai.cn' in current_url and 'login' not in current_url.lower()
    except:
        return False

def open_community_page():
    print('🌐 打开脉脉社区页面...')
    subprocess.run([
        'agent-browser', '--session', SESSION_NAME,
        'open', 'https://maimai.cn/community/home/recommended'
    ], capture_output=True)
    time.sleep(5)
    
    if check_login():
        print('✅ 登录状态正常')
        return True
    else:
        print('❌ 登录状态失效')
        return False

def human_like_sleep(min_sec=0.5, max_sec=2.0):
    sleep_time = random.uniform(min_sec, max_sec)
    time.sleep(sleep_time)

def scroll_to_load_more():
    js_code = '''
    (function() {
        const currentScroll = window.pageYOffset
        const targetScroll = currentScroll + window.innerHeight * 1.2
        const distance = targetScroll - currentScroll
        const duration = 600 + Math.random() * 400
        const startTime = performance.now()
        
        function scroll() {
            const elapsed = performance.now() - startTime
            const progress = Math.min(elapsed / duration, 1)
            const easeProgress = 1 - Math.pow(1 - progress, 3)
            window.scrollTo(0, currentScroll + distance * easeProgress)
            if (progress < 1) {
                requestAnimationFrame(scroll)
            }
        }
        scroll()
        return true
    })();
    '''
    execute_js(js_code)
    human_like_sleep(1, 2)

def click_see_more():
    js_code = '''
    (function() {
        const buttons = Array.from(document.querySelectorAll('*')).filter(el => 
            el.textContent.trim() === '查看更多' && 
            getComputedStyle(el).display !== 'none'
        );
        
        let clicked = 0
        buttons.forEach(btn => {
            try {
                btn.scrollIntoView({behavior: 'smooth', block: 'center'});
                setTimeout(() => btn.click(), 100);
                clicked += 1;
            } catch(e) {}
        });
        
        return clicked;
    })();
    '''
    result = execute_js(js_code, timeout=30)
    try:
        clicked = int(result) if result else 0
        return clicked
    except:
        return 0

def extract_posts_with_content():
    js_code = '''
    (function() {
        const posts = []
        const allText = document.body.innerText
        const lines = allText.split('\\\\n')
        
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim()
            if (!line) continue
            
            if (line.length > 0 && line.length < 50 && 
                i + 1 < lines.length && 
                lines[i + 1].trim().length > 0 &&
                !line.startsWith('http') &&
                !line.includes('查看更多') &&
                !line.includes('评论') &&
                !line.includes('点赞') &&
                !line.includes('分享') &&
                line.length > 1) {
                
                let contentLines = []
                let j = i + 2
                let likes = 0
                let comments = 0
                
                while (j < lines.length) {
                    const innerLine = lines[j].trim()
                    
                    if (!innerLine) {
                        j += 1
                        continue
                    }
                    
                    if (innerLine === '分享') {
                        j += 1
                        if (j < lines.length && lines[j].trim().match(/^\\\\d+$/)) {
                            likes = parseInt(lines[j].trim())
                            j += 1
                        }
                        if (j < lines.length && lines[j].trim().match(/^\\\\d+$/)) {
                            comments = parseInt(lines[j].trim())
                        }
                        break
                    }
                    
                    if (innerLine.match(/^\\\\d+$/).trim().length <= 4) {
                        if (likes === 0) {
                            likes = parseInt(innerLine)
                        } else {
                            comments = parseInt(innerLine)
                        }
                        j += 1
                        continue
                    }
                    
                    if (innerLine === '查看更多') {
                        j += 1
                        continue
                    }
                    
                    if (j > i + 5 && 
                        innerLine.length > 0 && 
                        innerLine.length < 50 && 
                        !innerLine.startsWith('http') &&
                        j + 1 < lines.length) {
                        
                        const farLine = lines[j+1].trim()
                        if (farLine.length > 20) {
                            break
                        }
                    }
                    
                    contentLines.push(innerLine)
                    j += 1
                }
                
                const content = contentLines.join(' ').trim()
                
                if (content && content.length > 10) {
                    posts.push({
                        author: line,
                        author_title: lines[i + 1].trim(),
                        content: content,
                        likes: likes,
                        comments: comments
                    })
                }
            }
        }
        
        return posts;
    })();
    '''
    result = execute_js(js_code, timeout=60)
    try:
        posts = json.loads(result)
        return posts
    except:
        return []

def init_db():
    db_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data', 'maimai_posts.db')
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            post_id TEXT UNIQUE,
            author TEXT,
            author_title TEXT,
            content TEXT,
            post_time TEXT,
            likes INTEGER DEFAULT 0,
            comments INTEGER DEFAULT 0,
            shares INTEGER DEFAULT 0,
            crawl_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def save_post(conn, post_data, crawl_date):
    c = conn.cursor()
    post_id = str(hash(post_data['content']))
    try:
        c.execute('''
            INSERT INTO posts 
            (post_id, author, author_title, content, crawl_date, likes, comments)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            post_id,
            post_data['author'],
            post_data['author_title'],
            post_data['content'],
            crawl_date,
            post_data['likes'],
            post_data['comments']
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def main():
    print('=' * 70)
    print('脉脉社区爬虫 - 300条帖子爬取 + 情感分析 + 飞书推送')
    print('=' * 70)
    
    if not open_community_page():
        print('❌ 请先在浏览器中登录脉脉，然后重新运行')
        return
    
    crawl_date = datetime.now().strftime('%Y-%m-%d')
    conn = init_db()
    
    print(f'\\n📅 爬取日期: {crawl_date}')
    print(f'🎯 目标: 收集 {TARGET_COUNT} 条新帖子')
    
    all_posts = []
    saved_count = 0
    scroll_count = 0
    max_scrolls = 100
    
    print('\\n开始爬取...')
    
    while saved_count < TARGET_COUNT and scroll_count < max_scrolls:
        scroll_count += 1
        
        clicked = click_see_more()
        if clicked > 0:
            print(f'  点击了 {clicked} 个「查看更多」按钮')
            time.sleep(1)
        
        posts = extract_posts_with_content()
        
        if not posts:
            print(f'  第 {scroll_count} 次滚动: 未提取到新帖子')
            scroll_to_load_more()
            continue
        
        new_posts = 0
        for post in posts:
            if save_post(conn, post, crawl_date):
                all_posts.append(post)
                saved_count += 1
                new_posts += 1
        
        print(f'  第 {scroll_count} 次滚动: +{new_posts} 条新帖子 (累计: {saved_count}/{TARGET_COUNT})')
        
        if saved_count >= TARGET_COUNT:
            break
        
        scroll_to_load_more()
    
    conn.close()
    print(f'\\n✅ 爬取完成! 共收集 {saved_count} 条新帖子')
    
    if saved_count == 0:
        print('❌ 没有新帖子，跳过分析和推送')
        return
    
    print('\\n📊 开始生成分析报告...')
    
    # 使用 analysis_report.py 生成完整报告
    report = analysis_report.generate_report()
    
    os.makedirs('outputs', exist_ok=True)
    date_str = datetime.now().strftime('%Y%m%d')
    report_path = f'outputs/maimai_analysis_report_{date_str}.md'
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f'✅ 报告已保存: {report_path}')
    
    print('\\n📤 推送到飞书...')
    # 从数据库获取最新的帖子用于推送
    conn = sqlite3.connect('data/maimai_posts.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('SELECT content, author, author_title, likes, comments FROM posts ORDER BY id DESC LIMIT 300')
    posts_for_push = c.fetchall()
    conn.close()
    
    # 转换格式
    posts_list = []
    for p in posts_for_push:
        posts_list.append({
            'content': p['content'],
            'author': p['author'],
            'author_title': p['author_title'],
            'likes': p['likes'],
            'comments': p['comments']
        })
    
    send_to_feishu(report, posts_list)
    
    print('\\n' + '=' * 70)
    print('✅ 全部任务完成!')
    print('=' * 70)

if __name__ == '__main__':
    main()
'''

with open('main.py', 'w', encoding='utf-8') as f:
    f.write(content)

print('✅ main.py 生成成功')
