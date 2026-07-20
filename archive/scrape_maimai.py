#!/usr/bin/env python3
import json
import requests
from bs4 import BeautifulSoup
import re
from collections import Counter
import jieba
import jieba.analyse

cookies_str = "HWWAFSESTIME=1783739690275; HWWAFSESID=8ac1c8bcdbf917072c; AGL_USER_ID=b4553d80-00d0-462b-bcbb-e6dec3177b0d; browser_fingerprint=30E63CFF; _buuid=7183e158-e809-4da4-acd9-75e7126cfd6a; seid=s1783831236023; guid=Gx4EGx0EGBgEGB4eVhseGB4YHhsaVhwZBB0ZHwVDWEtMS3kKGgQaBBoEGh8bBU9HRVhCaQoDRUFJT20KT0FDRgoGZmd+YmECChwZBB0ZHwVeQ2FIT31PRlpaawoDHXUfG3UaGwpyCnllCklLZwpGT15EYwoRQllFXkRDSUtnAgoaBB8FS0ZGQ1BFZw==; maimai_pc_login_show_tooltip=1; u=168928226; u.sig=zJN-cw6k4_R91ySuYtqrMveqZXk; access_token=1.ed855b061c65fe41469f9c0c3892bd44; access_token.sig=612H01xALjybAWxxYzCRk4SavjM; channel=www; channel.sig=tNJvAmArXf-qy3NgrB7afdGlanM; maimai_version=4.0.0; maimai_version.sig=kbniK4IntVXmJq6Vmvk3iHsSv-Y; session=eyJzZWNyZXQiOiIxTVpGTk1Pa1RHUHN5OURCbnFfWklOUHYiLCJ1IjoiMTY4OTI4MjI2IiwiX2V4cGlyZSI6MTc4MzkxNzgwNTU1MiwiX21heEFnZSI6ODY0MDAwMDB9; session.sig=ixyfoAZ5pssUpp351SHacZmuEdc; DATE=1783831405888; crystal=U2FsdGVkX1+8tNXBuZ3y+4zE8YJ8/g9YmRKmHA6txNvuH9LeARvz2+xztHFJcldzIS+2ENqHjFpct12bn3ujuqeCIjUvsw/LYG7Rv6ohC4W204lv0mblHQQBf5QNX3+0HrT+5a+XSxDAky9tTIrJZfIQdymC6UrKCNMr22x/dyqKunMWocM3hM6WD1zH2DiNuGaZUSEU7GXWoe34PlOY7++wA1OEPzIv6QRif47IXe8hM/E9y0n1/UUOMU+RPgqE; assva6=U2FsdGVkX1/DPsRSxVY10Bv5/yPJLR39t75q/lgU4mw=; assva5=U2FsdGVkX1/HfM7ctAS5hpEtdjm8XI3pV3ph35/WBD/hSci3UZGc5nvmnN+y3u+RTgvXOzQxn8BKx2CUW25W6g==; cmci9xde=U2FsdGVkX19rF+pPnmIhZrk/V8ZFQ4xOj64osNHoBwiAeBL3Tvdzv/Qj5xRA1ovUy7athUyrUkq3PYWL+0XiiQ==; pmck9xge=U2FsdGVkX1+7MbcyzW2+Ef31wzpVKoFRgture+WEsSo=; vmce9xdq=U2FsdGVkX19wg97kMzDm0Uku0kDzeYtO9gpdIjocgCHiePrUCt1tzbt3/u1Kd8qUFWdsSW0ycr0LBKUqznqp2MWCCMkhAf0meXhZz+KN1a84zICEPIiCsvCA+vOo90pFrArqWCAmAk6/A2REATpeBG73oUyGZUgfa2tKGuzMi4Y=; maimai_pc_chat_max_mid=2336676766; csrftoken=EH9QjMeT-q19kE2_4mrBOC_8XHoSC3Zhi5l8"

def parse_cookies(cookie_str):
    cookies = {}
    for item in cookie_str.split('; '):
        if '=' in item:
            key, value = item.split('=', 1)
            cookies[key] = value
    return cookies

headers = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/150.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    'Accept-Encoding': 'gzip, deflate, br, zstd',
    'Cache-Control': 'no-cache',
    'Pragma': 'no-cache',
    'sec-ch-ua': '"Not;A=Brand";v="8", "Chromium";v="150", "Google Chrome";v="150"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'document',
    'sec-fetch-mode': 'navigate',
    'sec-fetch-site': 'same-origin',
    'sec-fetch-user': '?1',
    'upgrade-insecure-requests': '1',
    'referer': 'https://maimai.cn/community/home/recommended'
}

def get_community_data():
    cookies = parse_cookies(cookies_str)
    url = 'https://maimai.cn/community/home/recommended'
    
    print(f"正在访问: {url}")
    response = requests.get(url, headers=headers, cookies=cookies)
    
    print(f"状态码: {response.status_code}")
    print(f"响应长度: {len(response.text)}")
    
    with open('maimai_response.html', 'w', encoding='utf-8') as f:
        f.write(response.text)
    
    return response.text

def extract_posts(html):
    soup = BeautifulSoup(html, 'html.parser')
    
    posts = []
    
    script_tags = soup.find_all('script')
    for script in script_tags:
        if script.string and '__NEXT_DATA__' in script.string:
            try:
                json_text = script.string.split('JSON.parse(')[1].split(')')[0]
                json_text = json_text.strip().strip('"').strip("'")
                json_text = json_text.replace('\\"', '"').replace('\\\\', '\\')
                data = json.loads(json_text)
                print("找到 NEXT_DATA")
                
                with open('next_data.json', 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                
            except Exception as e:
                print(f"解析 NEXT_DATA 失败: {e}")
    
    return posts

def analyze_keywords(texts):
    all_text = ' '.join(texts)
    
    keywords = jieba.analyse.extract_tags(all_text, topK=50, withWeight=True)
    
    words = jieba.lcut(all_text)
    stop_words = {'的', '了', '在', '是', '我', '有', '和', '就', '都', '而', '及', '与', '等', '也', '对', '这个', '一个', '什么', '如何', '怎么', '为什么', '可以', '自己', '现在', '没有', '就是', '还是', '但是', '因为', '所以', '如果', '然后', '还是'}
    filtered_words = [w for w in words if len(w) > 1 and w not in stop_words]
    word_counts = Counter(filtered_words).most_common(30)
    
    return keywords, word_counts

if __name__ == '__main__':
    html = get_community_data()
    posts = extract_posts(html)
    
    if len(html) > 10000:
        print("\n页面获取成功！正在分析...")
        
        texts = re.findall(r'[\u4e00-\u9fa5]{2,}', html)
        print(f"找到 {len(texts)} 个中文片段")
        
        keywords, word_counts = analyze_keywords(texts[:1000])
        
        print("\n=== TOP 关键词 (TF-IDF) ===")
        for word, weight in keywords[:20]:
            print(f"{word}: {weight:.4f}")
        
        print("\n=== 词频统计 ===")
        for word, count in word_counts[:20]:
            print(f"{word}: {count}")
