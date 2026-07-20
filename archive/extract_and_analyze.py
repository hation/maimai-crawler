#!/usr/bin/env python3
import json
import re
from collections import Counter
import jieba
import jieba.analyse
from datetime import datetime
import subprocess
import base64

def extract_from_browser():
    js_code = 'document.body.innerText'
    
    encoded = base64.b64encode(js_code.encode()).decode()
    
    result = subprocess.run(
        ['agent-browser', '--session', 'maimai', 'eval', '-b', encoded],
        capture_output=True,
        text=True
    )
    
    output = result.stdout.strip()
    
    # 处理双重编码
    try:
        # 先尝试直接解析
        if output.startswith('"') and output.endswith('"'):
            output = json.loads(output)
        return output
    except:
        return output

def analyze_content(all_text):
    texts = re.findall(r'[\u4e00-\u9fa5]{2,}', all_text)
    
    stop_words = {
        '的', '了', '在', '是', '我', '有', '和', '就', '都', '而', '及', '与', '等', '也',
        '对', '这个', '一个', '什么', '如何', '怎么', '为什么', '可以', '自己', '现在',
        '没有', '就是', '还是', '但是', '因为', '所以', '如果', '然后', '我们', '你们',
        '他们', '她们', '它们', '这样', '那样', '时候', '今天', '明天', '昨天', '一下',
        '一些', '很多', '非常', '真的', '其实', '觉得', '感觉', '知道', '看到', '听说',
        '比较', '应该', '可能', '已经', '不是', '不会', '不要', '不能', '那个', '这个',
        '哪个', '哪些', '哪里', '这里', '那里', '出来', '起来', '一下', '一下下', '内容',
        '反馈', '过激', '言辞', '虚假', '搬运', '广告', '不看', '举报', '性别歧视',
        '假内', '洗稿', '推荐', '优化', '减少', '抄袭', '侵权', '疑似', '不感兴趣',
        '成功', '感谢', '职业', '产品', '小时', '其他', '展开', '原文', '评论', '分享',
        '收藏', '点赞', '回复', '更多', '楼主', '发言', '社区', '脉脉', '查看', '公司',
        '工作', '大家', '现在', '因为', '所以', '但是', '还是', '就是', '已经', '可能',
        '没有', '自己', '可以', '什么', '怎么', '为什么', '如何', '一个', '这个', '这样',
        '那样', '时候', '今天', '明天', '昨天', '一下', '一些', '很多', '非常', '真的',
        '其实', '觉得', '感觉', '知道', '看到', '听说', '比较', '应该', '刚刚', '小时',
        '员工', '之前', '之后', '现在', '还有', '开始', '发现', '需要', '问题', '时间',
        '朋友', '不是', '不会', '不要', '不能', '大家', '他们', '她们', '它们', '我们',
        '你们', '一些', '很多', '非常', '真的', '其实', '觉得', '感觉', '知道', '看到',
        '项目', '生活', '未来', '现在', '一直', '不会', '不是', '不要', '不能', '大家',
        '时候', '现在', '还有', '开始', '发现', '需要', '问题', '时间', '朋友', '分享',
        '查看', '更多', '评论', '收藏', '点赞', '回复', '分享', '举报', '更多', '楼主',
        '发言', '社区', '脉脉', '北京', '员工', '年前', '大家', '自己', '没有', '不是',
        '还是', '就是', '已经', '可能', '因为', '所以', '但是', '如果', '然后', '我们',
        '你们', '他们', '她们', '它们', '这样', '那样', '时候', '今天', '明天', '昨天',
        '一下', '一下下', '一些', '很多', '非常', '真的', '其实', '觉得', '感觉', '知道',
        '看到', '听说', '比较', '应该', '刚刚', '小时', '之前', '之后', '现在', '还有',
        '开始', '发现', '需要', '问题', '时间', '朋友', '生活', '未来', '现在', '一直',
        '不会', '不是', '不要', '不能', '大家', '时候', '现在', '还有', '开始', '发现',
        '需要', '问题', '时间', '朋友', '分享', '查看', '更多', '评论', '收藏', '点赞',
        '回复', '分享', '举报', '更多', '楼主', '发言', '社区', '脉脉', '北京', '员工',
        '年前', '大家', '自己', '没有', '不是', '还是', '就是', '已经', '可能', '因为',
        '所以', '但是', '如果', '然后', '我们', '你们', '他们', '她们', '它们', '这样',
        '那样', '时候', '今天', '明天', '昨天', '一下', '一下下', '一些', '很多', '非常',
        '真的', '其实', '觉得', '感觉', '知道', '看到', '听说', '比较', '应该', '刚刚',
        '小时', '之前', '之后', '现在', '还有', '开始', '发现', '需要', '问题', '时间',
        '朋友', '生活', '未来', '现在', '一直', '不会', '不是', '不要', '不能', '大家'
    }
    
    all_text_clean = ' '.join(texts)
    
    keywords = jieba.analyse.extract_tags(all_text_clean, topK=100, withWeight=True, allowPOS=('n', 'vn', 'v'))
    
    words = jieba.lcut(all_text_clean)
    filtered_words = [w for w in words if len(w) > 1 and w not in stop_words]
    word_counts = Counter(filtered_words).most_common(50)
    
    return keywords, word_counts, texts

def find_topics(texts):
    topic_patterns = [
        r'#([^#]+)#',
        r'【([^】]+)】',
        r'话题[：:]\s*([^\n]+)',
        r'讨论[：:]\s*([^\n]+)',
    ]
    
    topics = []
    for text in texts:
        for pattern in topic_patterns:
            matches = re.findall(pattern, text)
            topics.extend(matches)
    
    return Counter(topics).most_common(20)

def generate_report(keywords, word_counts, topics, text_count):
    report = f"""
{'='*60}
           脉脉社区热门话题分析报告
{'='*60}
生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
分析文本片段数: {text_count}
{'='*60}

【一、核心关键词 TOP 30 (TF-IDF权重)】
"""
    for i, (word, weight) in enumerate(keywords[:30], 1):
        report += f"{i:2d}. {word:<10} 权重: {weight:.4f}\n"
    
    report += f"""

【二、高频词汇 TOP 20】
"""
    for i, (word, count) in enumerate(word_counts[:20], 1):
        report += f"{i:2d}. {word:<10} 出现次数: {count}\n"
    
    report += f"""

【三、热门话题标签】
"""
    if topics:
        for i, (topic, count) in enumerate(topics, 1):
            report += f"{i:2d}. {topic:<20} 出现次数: {count}\n"
    else:
        report += "未找到明显的话题标签\n"
    
    report += f"""

【四、趋势分析】
根据关键词分析，当前脉脉社区关注的主要方向包括：

"""
    
    categories = {
        '职场发展': ['工作', '职场', '发展', '晋升', '薪资', '工资', '涨薪', '降薪', '收入', '年薪'],
        '招聘求职': ['招聘', '求职', '面试', 'offer', '简历', '内推', '跳槽', '应届生', '找工作'],
        '行业动态': ['行业', '互联网', 'IT', '金融', '地产', '教育', '医疗', '新能源', '芯片', 'AI'],
        '企业新闻': ['腾讯', '阿里', '百度', '字节', '美团', '京东', '华为', '小米', '网易', '快手', '联想', '大疆'],
        '就业形势': ['裁员', '优化', '失业', '毕业', '就业', '待业', '被优化'],
        '工作生活': ['加班', '996', '内卷', '躺平', '焦虑', '压力', '生活', '健康', '摸鱼', '摸鱼状态'],
        '创业投资': ['创业', '投资', '股权', '市值', 'IPO', '融资', '盈利', '亏损'],
        '情感生活': ['相亲', '恋爱', '结婚', '感情', '女朋友', '男朋友', '对象', '交往'],
    }
    
    keyword_dict = {word: weight for word, weight in keywords}
    
    for category, words in categories.items():
        scores = [keyword_dict.get(w, 0) for w in words]
        total_score = sum(scores)
        if total_score > 0.02:
            top_words = [w for w in words if keyword_dict.get(w, 0) > 0][:5]
            if top_words:
                report += f"• {category} (热度: {total_score:.2f}) - 关键词: {', '.join(top_words)}\n"
    
    report += f"""

【五、热点事件总结】
从关键词热度来看，当前脉脉社区最受关注的热点包括：
"""
    
    hot_keywords = [(word, weight) for word, weight in keywords if weight > 0.01][:10]
    for i, (word, weight) in enumerate(hot_keywords, 1):
        report += f"{i}. {word}\n"
    
    report += f"""

{'='*60}
                        报告结束
{'='*60}
"""
    return report

def main():
    print("正在从浏览器提取数据...")
    all_text = extract_from_browser()
    
    if all_text and len(all_text) > 100:
        print(f"文本总长度: {len(all_text)}")
        
        print("\n正在分析关键词...")
        keywords, word_counts, texts = analyze_content(all_text)
        
        print("正在提取话题...")
        topics = find_topics(texts)
        
        print("正在生成报告...")
        report = generate_report(keywords, word_counts, topics, len(texts))
        
        with open('maimai_analysis_report.txt', 'w', encoding='utf-8') as f:
            f.write(report)
        
        print("\n" + report)
        print("\n报告已保存到 maimai_analysis_report.txt")
    else:
        print("数据提取失败，请确保已登录脉脉并在社区页面")

if __name__ == '__main__':
    main()
