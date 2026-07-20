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

SESSION_NAME = 'maimai_autocrawl'
LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'outputs')

def init_dirs():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(DATA_DIR, exist_ok=True)
    os.makedirs(OUTPUT_DIR, exist_ok=True)

def log(message):
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_line = f'[{timestamp}] {message}'
    print(log_line)
    
    log_file = os.path.join(LOG_DIR, f'crawl_{datetime.now().strftime("%Y%m%d")}.log')
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(log_line + '\n')

AGENT_BROWSER_PATH = '/Users/xingan/.nvm/versions/node/v25.8.0/bin/agent-browser'

def execute_js(js_code, timeout=30):
    encoded = base64.b64encode(js_code.encode()).decode()
    result = subprocess.run(
        [AGENT_BROWSER_PATH, '--session', SESSION_NAME, 'eval', '-b', encoded],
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
            [AGENT_BROWSER_PATH, '--session', SESSION_NAME, 'get', 'url'],
            capture_output=True,
            text=True,
            timeout=10
        )
        current_url = result.stdout.strip()
        return 'maimai.cn' in current_url and 'login' not in current_url.lower()
    except:
        return False

def open_page():
    log('🌐 打开脉脉社区页面...')
    subprocess.run([
        AGENT_BROWSER_PATH, '--session', SESSION_NAME,
        'open', 'https://maimai.cn/community/home/recommended'
    ], capture_output=True)
    time.sleep(5)
    
    if check_login():
        log('✅ 登录状态正常')
        return True
    else:
        log('❌ 登录状态失效，需要重新登录')
        return False

def human_like_sleep(min_sec=0.5, max_sec=2.0):
    sleep_time = random.uniform(min_sec, max_sec)
    time.sleep(sleep_time)

def click_view_more():
    js_code = '''
    (function() {
        let clickedCount = 0;
        const buttons = Array.from(document.querySelectorAll('*')).filter(el => 
            el.innerText && el.innerText.trim() === '查看更多' && el.onclick
        );
        buttons.forEach(btn => {
            try {
                btn.click();
                clickedCount++;
            } catch(e) {}
        });
        return clickedCount;
    })();
    '''
    clicked = execute_js(js_code)
    if clicked and clicked > 0:
        log(f"✅ 点击了 {clicked} 个查看更多按钮")
        human_like_sleep(0.5, 1.0)
    return clicked

def scroll_to_load_more():
    js_code = '''
    (function() {
        const scrollHeight = document.body.scrollHeight;
        const currentScroll = window.pageYOffset;
        const windowHeight = window.innerHeight;
        const targetScroll = currentScroll + windowHeight * 1.5;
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
        return {from: currentScroll, to: targetScroll, height: scrollHeight};
    })();
    '''
    execute_js(js_code)
    human_like_sleep(1.5, 2.5)

def extract_posts():
    js_code = '''
    function extractPosts() {
        const posts = [];
        const allText = document.body.innerText;
        const lines = allText.split('\\n');
        
        for (let i = 0; i < lines.length; i++) {
            const line = lines[i].trim();
            if (!line) continue;
            
            if (i + 2 < lines.length) {
                const nextLine = lines[i+1] ? lines[i+1].trim() : '';
                const nextNextLine = lines[i+2] ? lines[i+2].trim() : '';
                
                if (line.length > 0 && line.length < 50 && 
                    nextLine.length > 0 &&
                    nextNextLine.length > 20 &&
                    !line.startsWith('http') &&
                    !line.includes('举报') &&
                    !line.includes('查看更多') &&
                    !line.includes('评论') &&
                    !line.includes('点赞') &&
                    line !== '分享') {
                    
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
                            author_title: nextLine,
                            content: content,
                            post_time: '',
                            likes: likes,
                            comments: comments,
                            shares: 0
                        });
                    }
                }
            }
        }
        
        return posts;
    }
    JSON.stringify(extractPosts());
    '''
    
    result = execute_js(js_code, timeout=60)
    try:
        posts = json.loads(result)
        return posts
    except:
        return []

def init_db():
    conn = sqlite3.connect(os.path.join(DATA_DIR, 'maimai_posts.db'))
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
            post_data['post_time'],
            post_data['likes'],
            post_data['comments'],
            post_data['shares'],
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

def crawl_posts(target_count=300):
    log('=' * 60)
    log('🚀 开始定时爬取脉脉社区数据')
    log('=' * 60)
    
    conn = init_db()
    crawl_date = datetime.now().strftime('%Y-%m-%d')
    
    try:
        if not open_page():
            log_crawl(conn, crawl_date, 0, 0, 'FAILED', '登录状态失效')
            conn.close()
            return False
        
        all_posts = []
        total_scrolls = 0
        max_scrolls = 60
        no_new_count = 0
        
        log(f'🎯 目标: {target_count} 条帖子')
        
        while len(all_posts) < target_count and total_scrolls < max_scrolls and no_new_count < 10:
            prev_count = len(all_posts)
            log(f'📜 当前已获取 {len(all_posts)} 条帖子，第 {total_scrolls + 1} 次滚动...')
            
            scroll_to_load_more()
            total_scrolls += 1
            
            click_view_more()
            
            posts = extract_posts()
            log(f"   本次提取 {len(posts)} 条帖子")
            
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
                log(f'   ⚠️  本轮没有新帖子，连续无新: {no_new_count}/10')
            else:
                no_new_count = 0
                log(f'   ✅ 新增 {new_in_batch} 条唯一帖子')
            
            if len(all_posts) >= target_count:
                break
        
        all_posts = all_posts[:target_count]
        
        new_count = 0
        for post in all_posts:
            if save_post(conn, post, crawl_date):
                new_count += 1
        
        log(f'📊 爬取完成！')
        log(f'   本次获取: {len(all_posts)} 条')
        log(f'   新增帖子: {new_count} 条')
        log(f'   总滚动次数: {total_scrolls} 次')
        
        log_crawl(conn, crawl_date, len(all_posts), new_count, 'SUCCESS')
        
        conn.close()
        return True
        
    except Exception as e:
        log(f'❌ 爬取失败: {str(e)}')
        log_crawl(conn, crawl_date, 0, 0, 'ERROR', str(e))
        conn.close()
        return False

if __name__ == '__main__':
    init_dirs()
    
    if len(sys.argv) > 1 and sys.argv[1] == 'test':
        log('🧪 测试模式 - 仅爬取50条帖子')
        success = crawl_posts(50)
        sys.exit(0 if success else 1)
    else:
        success = crawl_posts(300)
        sys.exit(0 if success else 1)
