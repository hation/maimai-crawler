#!/usr/bin/env python3
import sqlite3
from datetime import datetime

def show_stats():
    conn = sqlite3.connect('maimai_posts.db')
    c = conn.cursor()
    
    print('=' * 60)
    print(f'脉脉爬虫统计 - {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    print('=' * 60)
    
    c.execute('SELECT COUNT(*) FROM posts')
    total = c.fetchone()[0]
    print(f'\\n【总数据统计】')
    print(f'  数据库总帖子数: {total} 条')
    
    c.execute('SELECT COUNT(DISTINCT crawl_date) FROM posts')
    days = c.fetchone()[0]
    print(f'  累计爬取天数: {days} 天')
    
    print(f'\\n【每日爬取记录】')
    c.execute('''
        SELECT crawl_date, total_posts, new_posts, created_at 
        FROM crawl_log 
        ORDER BY crawl_date DESC
    ''')
    logs = c.fetchall()
    
    if logs:
        print(f'  {"日期":<12} {"爬取总数":<10} {"新增帖子":<10} {"时间":<20}')
        print(f'  {"-"*60}')
        for log in logs:
            print(f'  {log[0]:<12} {log[1]:<10} {log[2]:<10} {log[3]:<20}')
    else:
        print('  暂无爬取记录')
    
    print(f'\\n【按日期分组统计】')
    c.execute('''
        SELECT crawl_date, COUNT(*) as cnt 
        FROM posts 
        WHERE crawl_date IS NOT NULL 
        GROUP BY crawl_date 
        ORDER BY crawl_date DESC
    ''')
    daily = c.fetchall()
    
    if daily:
        print(f'  {"日期":<12} {"帖子数量":<10}')
        print(f'  {"-"*30}')
        for d in daily:
            print(f'  {d[0]:<12} {d[1]:<10}')
    
    conn.close()
    print('\\n' + '=' * 60)

if __name__ == '__main__':
    show_stats()
