#!/usr/bin/env python3
import subprocess
import base64
import json
import re
import sqlite3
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    return conn

def parse_posts_from_text(full_text):
    lines = full_text.split('\n')
    lines = [l.strip() for l in lines if l.strip()]
    
    posts = []
    i = 0
    
    while i < len(lines):
        line = lines[i]
        
        is_author_line = False
        if i + 2 < len(lines):
            next_line = lines[i+1]
            next_next_line = lines[i+2]
            
            if (len(line) < 30 and 
                not line.startswith('http') and 
                not line.isdigit() and
                line not in ['分享', '评论', '赞', '查看更多', '社区', '招聘', '企业号', '商业服务', '品牌号', '聊天', '发动态', '添加话题'] and
                len(next_line) < 100 and
                not next_line.isdigit()):
                
                content_preview = ' '.join(lines[i+2:i+5])
                if len(content_preview) > 20:
                    is_author_line = True
        
        if is_author_line:
            author = line
            author_title = lines[i+1]
            
            content_lines = []
            j = i + 2
            likes = 0
            comments = 0
            post_time = ''
            
            time_match = re.search(r'(\d+小时前|\d+分钟前|\d+天前|刚刚)', author_title)
            if time_match:
                post_time = time_match.group()
            
            while j < len(lines):
                next_line = lines[j]
                
                if next_line == '查看更多':
                    j += 1
                    continue
                
                if next_line == '分享':
                    j += 1
                    if j < len(lines) and lines[j].isdigit():
                        likes = int(lines[j])
                        j += 1
                    if j < len(lines) and lines[j].isdigit():
                        comments = int(lines[j])
                    break
                
                if next_line == '评论' and j + 1 < len(lines) and lines[j+1].isdigit():
                    comments = int(lines[j+1])
                    j += 2
                    continue
                
                if next_line.isdigit() and len(next_line) <= 4:
                    if j + 1 < len(lines) and lines[j+1] == '评论':
                        likes = int(next_line)
                    elif likes == 0:
                        likes = int(next_line)
                    else:
                        comments = int(next_line)
                    j += 1
                    continue
                
                if (j > i + 4 and 
                    len(next_line) < 30 and 
                    not next_line.startswith('http') and 
                    not next_line.isdigit() and
                    j + 1 < len(lines) and 
                    len(lines[j+1]) < 100):
                    break
                
                content_lines.append(next_line)
                j += 1
            
            content = ' '.join(content_lines)
            content = re.sub(r'\s+', ' ', content).strip()
            
            if content and len(content) > 10 and len(author) > 1:
                posts.append({
                    'author': author,
                    'author_title': author_title,
                    'content': content[:5000],
                    'post_time': post_time,
                    'likes': likes,
                    'comments': comments,
                    'shares': 0,
                    'raw_text': f"{author}\n{author_title}\n{content}"[:10000]
                })
            
            i = j - 1
        
        i += 1
    
    return posts

def save_post(conn, post_data):
    c = conn.cursor()
    post_id = str(hash(post_data['raw_text']))
    try:
        c.execute('''
            INSERT INTO posts 
            (post_id, author, author_title, content, post_time, 
             likes, comments, shares, raw_text)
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
            post_data['raw_text']
        ))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def main():
    print("="*60)
    print("脉脉帖子数据提取工具")
    print("="*60)
    
    conn = init_db()
    print("数据库已初始化: maimai_posts.db")
    
    print("\n正在从页面提取数据...")
    full_text = execute_js('document.body.innerText')
    
    if full_text and len(full_text) > 1000:
        print(f"页面文本长度: {len(full_text)}")
        
        posts = parse_posts_from_text(full_text)
        print(f"解析到 {len(posts)} 条帖子")
        
        saved_count = 0
        for i, post in enumerate(posts):
            if save_post(conn, post):
                saved_count += 1
                print(f"[{i+1}] 作者: {post['author']}")
                print(f"    头衔: {post['author_title']}")
                print(f"    时间: {post['post_time']}")
                print(f"    内容: {post['content'][:80]}...")
                print(f"    点赞: {post['likes']}, 评论: {post['comments']}")
                print()
        
        print(f"\n本次保存: {saved_count} 条")
        
        c = conn.cursor()
        c.execute('SELECT COUNT(*) FROM posts')
        total = c.fetchone()[0]
        print(f"数据库总帖子数: {total}")
        
        if total > 0:
            print("\n" + "="*60)
            print("数据库中的所有帖子:")
            print("="*60)
            c.execute('''
                SELECT id, author, author_title, content, post_time, likes, comments, created_at 
                FROM posts 
                ORDER BY id DESC
            ''')
            for row in c.fetchall():
                print(f"\n[帖子 #{row[0]}]")
                print(f"作者: {row[1]}")
                print(f"头衔: {row[2]}")
                print(f"内容: {row[3][:150]}...")
                print(f"发布时间: {row[4]}")
                print(f"互动: 点赞 {row[5]}, 评论 {row[6]}")
                print(f"采集时间: {row[7]}")
                print("-" * 60)
    else:
        print("数据提取失败，页面文本太短")
    
    conn.close()
    
    print("\n提示: 运行 'python3 extract_posts.py' 可以再次提取最新数据")

if __name__ == '__main__':
    main()
