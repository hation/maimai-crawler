#!/usr/bin/env python3
import sqlite3
from datetime import datetime

def main():
    conn = sqlite3.connect('maimai_posts.db')
    c = conn.cursor()
    
    c.execute('SELECT COUNT(*) FROM posts')
    total = c.fetchone()[0]
    print(f"数据库中共有 {total} 条帖子\n")
    
    print("=" * 80)
    print(f"{'ID':<4} {'作者':<15} {'头衔/公司':<25} {'点赞':<4} {'评论':<4} {'发布时间':<10}")
    print("=" * 80)
    
    c.execute('SELECT id, author, author_title, likes, comments, post_time, created_at FROM posts ORDER BY id DESC')
    for row in c.fetchall():
        id_, author, author_title, likes, comments, post_time, created_at = row
        print(f"{id_:<4} {author:<15} {author_title[:25]:<25} {likes:<4} {comments:<4} {post_time:<10}")
    
    print("\n" + "=" * 80)
    print("\n查看详细内容，请输入帖子ID（输入0退出）：")
    
    while True:
        try:
            post_id = int(input("> "))
            if post_id == 0:
                break
            
            c.execute('SELECT * FROM posts WHERE id = ?', (post_id,))
            row = c.fetchone()
            if row:
                print("\n" + "=" * 80)
                print(f"帖子 #{row[0]}")
                print(f"作者: {row[2]}")
                print(f"头衔/公司: {row[3]}")
                print(f"发布时间: {row[5]}")
                print(f"点赞: {row[6]}, 评论: {row[7]}, 分享: {row[8]}")
                print(f"采集时间: {row[9]}")
                print("-" * 80)
                print(f"内容:\n{row[4]}")
                print("=" * 80 + "\n")
            else:
                print("未找到该帖子")
        except ValueError:
            print("请输入有效的数字")
    
    conn.close()

if __name__ == '__main__':
    main()
