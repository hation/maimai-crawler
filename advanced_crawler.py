#!/usr/bin/env python3
import subprocess
import base64
import json
import sqlite3
import time
import random
import os
import sys
from datetime import datetime

# 确保 agent-browser 在 PATH 中（支持 nvm 安装）
NVM_BIN = os.path.expanduser('~/.nvm/versions/node/v25.8.0/bin')
if NVM_BIN not in os.environ.get('PATH', ''):
    os.environ['PATH'] = NVM_BIN + os.pathsep + os.environ.get('PATH', '')

SESSION_NAME = 'maimai_autocrawl'
TARGET_COUNT = 300

def execute_js(js_code, timeout=60):
    encoded = base64.b64encode(js_code.encode()).decode()
    result = subprocess.run(
        ['agent-browser', '--session-name', SESSION_NAME, 'eval', '-b', encoded],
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
            ['agent-browser', '--session-name', SESSION_NAME, 'get', 'url'],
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
        'agent-browser', '--session-name', SESSION_NAME,
        'open', 'https://maimai.cn/community/home/recommended'
    ], capture_output=True)
    time.sleep(5)
    
    if check_login():
        print('✅ 登录状态正常')
        return True
    else:
        print('❌ 登录状态失效，请先运行 python3 session_manager.py 登录')
        return False

def human_like_sleep(min_sec=0.5, max_sec=2.0):
    sleep_time = random.uniform(min_sec, max_sec)
    time.sleep(sleep_time)

def random_small_scroll():
    """随机小幅度滚动模拟人类浏览行为"""
    js_code = '''
    (function() {
        const currentScroll = window.pageYOffset;
        const scrollAmount = Math.floor(Math.random() * 300) - 150;
        window.scrollBy(0, scrollAmount);
        return scrollAmount;
    })();
    '''
    execute_js(js_code)
    human_like_sleep(0.5, 1)

def scroll_to_load_more():
    js_code = '''
    (function() {
        const scrollHeight = document.body.scrollHeight;
        const currentScroll = window.pageYOffset;
        const targetScroll = currentScroll + window.innerHeight * 1.5;
        const distance = targetScroll - currentScroll;
        const duration = 800 + Math.random() * 400;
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
        return {scrolled: targetScroll - currentScroll};
    })();
    '''
    execute_js(js_code)
    human_like_sleep(1.5, 2.5)

def click_see_more():
    js_code = '''
    (function() {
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
    })();
    '''
    result = execute_js(js_code, timeout=30)
    try:
        clicked = int(result) if result else 0
        if clicked > 0:
            print(f'   🔘 点击了 {clicked} 个"查看更多"按钮')
            time.sleep(0.8)
        return clicked
    except:
        return 0

def extract_posts_with_content():
    js_code = '''
    JSON.stringify((function() {
        const posts = [];
        const allText = document.body.innerText;
        const lines = allText.split('\\n');
        
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            if (!line) continue;
            
            if (line.length > 0 && line.length < 50 && 
                i + 1 < lines.length && 
                lines[i+1].trim().length > 0 &&
                !line.startsWith('http') &&
                !line.includes('举报') &&
                !line.includes('查看更多') &&
                !line.includes('评论') &&
                !line.includes('点赞') &&
                !line.includes('分享') &&
                line.length > 1) {
                
                let contentLines = [];
                let j = i + 2;
                let likes = 0;
                let comments = 0;
                
                while (j < lines.length) {
                    const innerLine = lines[j] ? lines[j].trim() : '';
                    
                    if (!innerLine) {
                        j++;
                        continue;
                    }
                    
                    if (innerLine === '分享') {
                        j++;
                        if (j < lines.length && lines[j].trim().match(/^\\d+$/)) {
                            likes = parseInt(lines[j].trim());
                            j++;
                        }
                        if (j < lines.length && lines[j].trim().match(/^\\d+$/)) {
                            comments = parseInt(lines[j].trim());
                        }
                        break;
                    }
                    
                    if (innerLine.match(/^\\d+$/) && innerLine.length <= 4) {
                        if (likes === 0) {
                            likes = parseInt(innerLine);
                        } else {
                            comments = parseInt(innerLine);
                        }
                        j++;
                        continue;
                    }
                    
                    if (innerLine === '查看更多') {
                        j++;
                        continue;
                    }
                    
                    if (j > i + 5 && 
                        innerLine.length > 0 && 
                        innerLine.length < 50 && 
                        !innerLine.startsWith('http') &&
                        j + 1 < lines.length) {
                        const farLine = lines[j+1] ? lines[j+1].trim() : '';
                        if (farLine.length > 20) {
                            break;
                        }
                    }
                    
                    contentLines.push(innerLine);
                    j++;
                }
                
                const content = contentLines.join(' ').trim();
                
                if (content && content.length > 10) {
                    posts.push({
                        author: line,
                        author_title: lines[i+1].trim(),
                        content: content,
                        likes: likes,
                        comments: comments
                    });
                }
            }
        }
        
        return posts;
    })());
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
    c.execute('''
        CREATE TABLE IF NOT EXISTS crawl_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crawl_date TEXT,
            crawl_time TEXT,
            total_posts INTEGER,
            new_posts INTEGER,
            status TEXT,
            error_message TEXT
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
            (post_id, author, author_title, content, post_time, 
             likes, comments, shares, crawl_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            post_id,
            post_data['author'],
            post_data['author_title'],
            post_data['content'],
            post_data.get('post_time', ''),
            post_data['likes'],
            post_data['comments'],
            post_data.get('shares', 0),
            crawl_date
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def log_crawl(conn, crawl_date, total_posts, new_posts, status, error_message=''):
    c = conn.cursor()
    c.execute('''
        INSERT INTO crawl_log 
        (crawl_date, crawl_time, total_posts, new_posts, status, error_message)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        crawl_date,
        datetime.now().strftime('%H:%M:%S'),
        total_posts,
        new_posts,
        status,
        error_message
    ))
    conn.commit()

def crawl_posts(target_count=TARGET_COUNT):
    print('=' * 70)
    print(f'🚀 脉脉深度爬虫 - 目标 {target_count} 条帖子')
    print('=' * 70)
    print(f'【反检测策略已启用】')
    print(f'  - 大跨度平滑滚动加载')
    print(f'  - 随机小幅度滚动模拟浏览（20%概率触发）')
    print(f'  - 1.5-2.5秒等待内容加载')
    print(f'  - 每5次滚动额外休息更长')
    print(f'✅ 自动点击"查看更多"获取完整内容')
    print(f'✅ 自动去重')
    print()
    
    conn = init_db()
    crawl_date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        if not open_community_page():
            log_crawl(conn, crawl_date, 0, 0, 'FAILED', '登录状态失效')
            conn.close()
            return False
        
        print('正在初始化页面...')
        human_like_sleep(1, 2)
        
        all_posts = []
        total_scrolls = 0
        total_see_more = 0
        no_new_count = 0
        max_scrolls = 100
        
        print(f'\n🎯 开始爬取，目标 {target_count} 条帖子...')
        print()
        
        while len(all_posts) < target_count and total_scrolls < max_scrolls and no_new_count < 15:
            prev_count = len(all_posts)
            
            sys.stdout.write(f'\r📜 进度: {len(all_posts)}/{target_count} 条 | 滚动: {total_scrolls}次 | 展开: {total_see_more}次')
            sys.stdout.flush()
            
            see_more_count = click_see_more()
            total_see_more += see_more_count
            
            posts = extract_posts_with_content()
            
            new_in_batch = 0
            for post in posts:
                post_id = str(hash(post['content']))
                
                is_duplicate = False
                for existing in all_posts:
                    if str(hash(existing['content'])) == post_id:
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    all_posts.append(post)
                    new_in_batch += 1
            
            if new_in_batch == 0:
                no_new_count += 1
            else:
                no_new_count = 0
            
            scroll_to_load_more()
            total_scrolls += 1
            
            if random.random() < 0.2:
                print('  (随机行为) 小幅调整浏览位置...')
                random_small_scroll()
            
            if total_scrolls % 5 == 0:
                human_like_sleep(2, 3)
        
        sys.stdout.write(f'\r✅ 爬取完成! 总计 {len(all_posts)} 条，滚动 {total_scrolls} 次，展开 {total_see_more} 次\n')
        
        print(f'\n💾 保存到数据库...')
        new_count = 0
        for post in all_posts:
            if save_post(conn, post, crawl_date):
                new_count += 1
        
        print(f'   新增: {new_count} 条，重复: {len(all_posts) - new_count} 条')
        
        log_crawl(conn, crawl_date, len(all_posts), new_count, 'SUCCESS')
        
        conn.close()
        return True
        
    except Exception as e:
        print(f'\n❌ 爬取失败: {str(e)}')
        import traceback
        traceback.print_exc()
        log_crawl(conn, crawl_date, 0, 0, 'ERROR', str(e))
        conn.close()
        return False

if __name__ == '__main__':
    crawl_posts(TARGET_COUNT)
