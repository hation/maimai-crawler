#!/usr/bin/env python3
import subprocess
import base64
import time

def scroll_and_load():
    print("正在向下滚动加载更多内容...")
    
    for i in range(5):
        result = subprocess.run(
            ['agent-browser', '--session', 'maimai', 'scroll', 'down', '1500'],
            capture_output=True,
            text=True
        )
        print(f"第 {i+1} 次滚动")
        time.sleep(2)
    
    print("滚动完成")

def get_url():
    result = subprocess.run(
        ['agent-browser', '--session', 'maimai', 'get', 'url'],
        capture_output=True,
        text=True
    )
    print("当前URL:", result.stdout.strip())

if __name__ == '__main__':
    get_url()
    scroll_and_load()
