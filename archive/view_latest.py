#!/usr/bin/env python3
import sqlite3
from datetime import datetime

def view_latest(limit=20):
    conn = sqlite3.connect('maimai_posts.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    print('=' * 80)
    print(f'最新 {limit} 条帖子')
    print('=' * 80)
    
    c.execute('''
        SELECT * FROM posts 
        ORDER BY id DESC 
        LIMIT ?
    ''', (limit,))
    
    rows = c.fetchall()
    
    for i, row in enumerate(rows, 1):
        print(f'\\n【{i}/{len(rows)}】 #{row["id"]}')
        print(f'  作者: {row["author"]}')
        print(f'  头衔: {row["author_title"]}')
        print(f'  时间: {row["post_time"] if row["post_time"] else "未知"}')
        print(f'  互动: 点赞 {row["likes"]}, 评论 {row["comments"]}')
        print(f'  爬取日期: {row["crawl_date"]}')
        print(f'  内容:')
        content = str(row["content"])
        if len(content) > 300:
            print(f'    {content[:300]}...')
        else:
            print(f'    {content}')
    
    conn.close()
    print('\\n' + '=' * 80)

if __name__ == '__main__':
    view_latest(30)
