#!/usr/bin/env python3
import subprocess
import base64
import json
import sqlite3
import time
from datetime import datetime

def execute_js(js_code):
    encoded = base64.b64encode(js_code.encode()).decode()
    result = subprocess.run(
        ['agent-browser', '--session', 'maimai', 'eval', '-b', encoded],
        capture_output=True,
        text=True
    )
    output = result.stdout.strip()
    try:
        if output.startswith('"') and output.endswith('"'):
            output = json.loads(output)
        return output
    except:
        return output

def init_db():
    conn = sqlite3.connect('maimai_posts.db')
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
            raw_text TEXT,
            crawl_date TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS crawl_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            crawl_date TEXT,
            total_posts INTEGER,
            new_posts INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def check_post_exists(conn, post_id):
    c = conn.cursor()
    c.execute('SELECT id FROM posts WHERE post_id = ?', (post_id,))
    return c.fetchone() is not None

def save_post(conn, post_data, crawl_date):
    c = conn.cursor()
    try:
        c.execute('''
            INSERT INTO posts 
            (post_id, author, author_title, content, post_time, 
             likes, comments, shares, raw_text, crawl_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            post_data['post_id'],
            post_data['author'],
            post_data['author_title'],
            post_data['content'],
            post_data['post_time'],
            post_data['likes'],
            post_data['comments'],
            post_data['shares'],
            post_data['raw_text'],
            crawl_date
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def scroll_and_load():
    print('正在滚动加载更多内容...')
    for i in range(15):
        execute_js('window.scrollBy(0, 1500)')
        time.sleep(1.5)
        print(f'  第 {i+1}/15 次滚动')
    time.sleep(3)

def extract_posts():
    js_code = '''
    function extractPosts() {
        const posts = [];
        const allText = document.body.innerText;
        const lines = allText.split('\\n');
        let currentPost = null;
        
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
                    let postTime = '';
                    
                    const timeMatch = nextLine.match(/(\\d+小时前|\\d+分钟前|\\d+天前|刚刚)/);
                    if (timeMatch) {
                        postTime = timeMatch[0];
                    }
                    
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
                        const rawText = line + '\\n' + nextLine + '\\n' + content;
                        posts.push({
                            author: line,
                            author_title: nextLine,
                            content: content,
                            post_time: postTime,
                            likes: likes,
                            comments: comments,
                            shares: 0,
                            raw_text: rawText
                        });
                    }
                }
            }
        }
        
        return posts;
    }
    JSON.stringify(extractPosts());
    '''
    
    result = execute_js(js_code)
    try:
        posts = json.loads(result)
        return posts
    except:
        return []

def crawl_posts(target_count=300):
    print('=' * 60)
    print(f'脉脉每日爬虫 - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 60)
    
    conn = init_db()
    crawl_date = datetime.now().strftime('%Y-%m-%d')
    
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM crawl_log WHERE crawl_date = ?', (crawl_date,))
    if c.fetchone()[0] > 0:
        print(f'今天 ({crawl_date}) 已经爬取过了，跳过')
        conn.close()
        return
    
    all_posts = []
    total_scrolls = 0
    max_scrolls = 30
    
    while len(all_posts) < target_count and total_scrolls < max_scrolls:
        print(f'\\n当前已获取 {len(all_posts)} 条帖子，继续加载...')
        
        scroll_and_load()
        total_scrolls += 1
        
        posts = extract_posts()
        print(f'本次提取到 {len(posts)} 条帖子')
        
        for post in posts:
            post['post_id'] = str(hash(post['raw_text']))
            
            is_duplicate = False
            for existing in all_posts:
                if existing['post_id'] == post['post_id']:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                all_posts.append(post)
        
        if len(all_posts) >= target_count:
            break
    
    all_posts = all_posts[:target_count]
    print(f'\\n共获取 {len(all_posts)} 条唯一帖子')
    
    new_count = 0
    for i, post in enumerate(all_posts, 1):
        if save_post(conn, post, crawl_date):
            new_count += 1
            print(f'[{i}/{len(all_posts)}] 新增: {post[\"author\"]} - {post[\"content\"][:40]}...')
        else:
            print(f'[{i}/{len(all_posts)}] 已存在: {post[\"author\"]}')
    
    c.execute('''
        INSERT INTO crawl_log (crawl_date, total_posts, new_posts)
        VALUES (?, ?, ?)
    ''', (crawl_date, len(all_posts), new_count))
    conn.commit()
    
    print('\\n' + '=' * 60)
    print(f'爬取完成！')
    print(f'  爬取日期: {crawl_date}')
    print(f'  本次获取: {len(all_posts)} 条')
    print(f'  新增帖子: {new_count} 条')
    print('=' * 60)
    
    conn.close()

if __name__ == '__main__':
    crawl_posts(300)
