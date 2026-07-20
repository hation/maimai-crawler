#!/usr/bin/env python3
import sqlite3
import jieba
import jieba.analyse
from collections import Counter, defaultdict
from datetime import datetime
import re
import json
import os

class SentimentAnalyzer:
    def __init__(self, dict_path='sentiment_dict.json'):
        self.dict_path = dict_path
        self.positive_words = set()
        self.negative_words = set()
        self.word_counts = defaultdict(lambda: {'pos': 0, 'neg': 0, 'neutral': 0})
        self.load_dict()
    
    def load_dict(self):
        if os.path.exists(self.dict_path):
            with open(self.dict_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.positive_words = set(data.get('positive', []))
                self.negative_words = set(data.get('negative', []))
        else:
            self.init_default_dict()
    
    def init_default_dict(self):
        self.positive_words = {
            '好', '优秀', '厉害', '棒', '强', '不错', '可以', '成功', '稳定', '高薪',
            '喜欢', '开心', '快乐', '满意', '惊喜', '推荐', '感谢', '幸福', '机会',
            '希望', '未来', '成长', '进步', '提升', '收获', '靠谱', '福利', '待遇',
            '内推', 'offer', '入职', '晋升', '涨薪', '加薪', 'N+1', '赔偿', '牛逼',
            '牛', '666', '赞', '好评', '给力', '棒', '爽', '舒服', '顺利', 'ok', 'OK',
            '赢', '胜利', '乐观', '积极', '正能量', '稳', '安心', '放心', '真香'
        }
        self.negative_words = {
            '裁员', '优化', '失业', '被裁', '焦虑', '压力', '累', '崩溃', '失望',
            '后悔', '吐槽', '坑', '恶心', '卷', '内卷', '996', '加班', '降薪',
            '拖欠', '裁员潮', '毕业', '失业金', '危机', '瓶颈', '迷茫', '担心',
            '害怕', '难受', '痛苦', '心酸', '卑微', '难', '困难', '不容易', '惨',
            '凉', '凉了', '崩', '崩了', '跪', '凉凉', '焦虑', '内卷', 'PUA', 'pua',
            '压榨', '剥削', '跑路', '跑了', '劝退', '走人', '被开', '失业', '找不到'
        }
        self.save_dict()
    
    def save_dict(self):
        data = {
            'positive': list(self.positive_words),
            'negative': list(self.negative_words),
            'updated_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        with open(self.dict_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def analyze_sentiment(self, text):
        words = jieba.lcut(text)
        
        pos_count = sum(1 for w in words if w in self.positive_words)
        neg_count = sum(1 for w in words if w in self.negative_words)
        
        total = pos_count + neg_count
        
        if total == 0:
            sentiment = 'neutral'
            confidence = 0.5
        else:
            pos_ratio = pos_count / total
            if pos_ratio > 0.6:
                sentiment = 'positive'
                confidence = pos_ratio
            elif pos_ratio < 0.4:
                sentiment = 'negative'
                confidence = 1 - pos_ratio
            else:
                sentiment = 'neutral'
                confidence = 0.5
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'pos_count': pos_count,
            'neg_count': neg_count,
            'words_found': total,
            'matched_words': {
                'positive': [w for w in words if w in self.positive_words],
                'negative': [w for w in words if w in self.negative_words]
            }
        }
    
    def discover_new_words(self, texts, min_occurrence=5):
        all_words = []
        for text in texts:
            words = jieba.lcut(text)
            all_words.extend(words)
        
        word_freq = Counter(all_words)
        
        candidates = []
        for word, freq in word_freq.most_common():
            if len(word) >= 2 and freq >= min_occurrence:
                if word not in self.positive_words and word not in self.negative_words:
                    candidates.append((word, freq))
        
        return candidates
    
    def analyze_word_context(self, word, texts, window_size=5):
        contexts = []
        for text in texts:
            words = jieba.lcut(text)
            if word in words:
                idx = words.index(word)
                start = max(0, idx - window_size)
                end = min(len(words), idx + window_size + 1)
                context = words[start:end]
                contexts.append(' '.join(context))
        
        return contexts
    
    def learn_from_high_confidence(self, posts_data, threshold=0.8):
        new_positive = set()
        new_negative = set()
        
        for post in posts_data:
            result = self.analyze_sentiment(post)
            
            if result['confidence'] >= threshold:
                words = jieba.lcut(post)
                
                if result['sentiment'] == 'positive':
                    for word in words:
                        if len(word) >= 2 and word not in self.negative_words:
                            self.word_counts[word]['pos'] += 1
                elif result['sentiment'] == 'negative':
                    for word in words:
                        if len(word) >= 2 and word not in self.positive_words:
                            self.word_counts[word]['neg'] += 1
        
        pos_candidates = []
        neg_candidates = []
        
        for word, counts in self.word_counts.items():
            total = counts['pos'] + counts['neg']
            if total >= 3:
                pos_ratio = counts['pos'] / total
                if pos_ratio >= 0.7 and word not in self.positive_words:
                    pos_candidates.append((word, pos_ratio, counts['pos']))
                elif pos_ratio <= 0.3 and word not in self.negative_words:
                    neg_candidates.append((word, 1 - pos_ratio, counts['neg']))
        
        pos_candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)
        neg_candidates.sort(key=lambda x: (x[1], x[2]), reverse=True)
        
        return {
            'positive_candidates': pos_candidates[:20],
            'negative_candidates': neg_candidates[:20]
        }
    
    def add_words(self, words, sentiment='positive'):
        added = []
        for word in words:
            if sentiment == 'positive' and word not in self.negative_words:
                self.positive_words.add(word)
                added.append(word)
            elif sentiment == 'negative' and word not in self.positive_words:
                self.negative_words.add(word)
                added.append(word)
        
        self.save_dict()
        return added
    
    def get_stats(self):
        return {
            'positive_words': len(self.positive_words),
            'negative_words': len(self.negative_words),
            'total_words': len(self.positive_words) + len(self.negative_words)
        }

def main():
    print('=' * 60)
    print('情感分析词典优化工具')
    print('=' * 60)
    
    analyzer = SentimentAnalyzer()
    
    print(f'\n当前词典状态:')
    stats = analyzer.get_stats()
    print(f'  正面词汇: {stats["positive_words"]} 个')
    print(f'  负面词汇: {stats["negative_words"]} 个')
    print(f'  总计: {stats["total_words"]} 个')
    
    conn = sqlite3.connect('maimai_posts.db')
    c = conn.cursor()
    c.execute('SELECT content FROM posts WHERE content IS NOT NULL LIMIT 300')
    posts = [row[0] for row in c.fetchall()]
    conn.close()
    
    print(f'\n分析样本数: {len(posts)} 条帖子')
    
    print(f'\n【步骤 1】发现潜在新词...')
    candidates = analyzer.discover_new_words(posts, min_occurrence=3)
    print(f'  发现 {len(candidates)} 个候选词 (出现>=3次)')
    print(f'  TOP 20 高频词:')
    for i, (word, freq) in enumerate(candidates[:20], 1):
        print(f'    {i:2d}. {word:<10} {freq:3d}次')
    
    print(f'\n【步骤 2】基于高置信度样本学习新词...')
    result = analyzer.learn_from_high_confidence(posts)
    
    print(f'\n  正面候选词 (出现≥3次，正面倾向≥70%):')
    if result['positive_candidates']:
        for i, (word, ratio, count) in enumerate(result['positive_candidates'][:10], 1):
            print(f'    {i:2d}. {word:<10} 置信度: {ratio:.1%} 出现: {count}次')
    else:
        print('    无')
    
    print(f'\n  负面候选词 (出现≥3次，负面倾向≥70%):')
    if result['negative_candidates']:
        for i, (word, ratio, count) in enumerate(result['negative_candidates'][:10], 1):
            print(f'    {i:2d}. {word:<10} 置信度: {ratio:.1%} 出现: {count}次')
    else:
        print('    无')
    
    print(f'\n【步骤 3】自动添加新词到词典...')
    
    words_to_add_pos = [w for w, r, c in result['positive_candidates'] if r >= 0.8 and c >= 5]
    words_to_add_neg = [w for w, r, c in result['negative_candidates'] if r >= 0.8 and c >= 5]
    
    if words_to_add_pos:
        added_pos = analyzer.add_words(words_to_add_pos, 'positive')
        print(f'  添加正面词汇: {added_pos}')
    
    if words_to_add_neg:
        added_neg = analyzer.add_words(words_to_add_neg, 'negative')
        print(f'  添加负面词汇: {added_neg}')
    
    print(f'\n【步骤 4】情感分析对比测试...')
    test_posts = posts[:5]
    
    print(f'\n  情感分析示例:')
    for i, post in enumerate(test_posts, 1):
        result = analyzer.analyze_sentiment(post)
        sentiment_emoji = '😊' if result['sentiment'] == 'positive' else '😢' if result['sentiment'] == 'negative' else '😐'
        print(f'\n  {i}. {sentiment_emoji} {result["sentiment"]} (置信度: {result["confidence"]:.1%})')
        print(f'     匹配到: 正面词 {result["pos_count"]} 个, 负面词 {result["neg_count"]} 个')
        if result['matched_words']['positive']:
            print(f'     正面词: {result["matched_words"]["positive"]}')
        if result['matched_words']['negative']:
            print(f'     负面词: {result["matched_words"]["negative"]}')
        print(f'     内容: {post[:80]}...')
    
    print(f'\n【最终词典状态】')
    stats = analyzer.get_stats()
    print(f'  正面词汇: {stats["positive_words"]} 个')
    print(f'  负面词汇: {stats["negative_words"]} 个')
    print(f'  总计: {stats["total_words"]} 个')
    
    print(f'\n词典已保存到: {analyzer.dict_path}')
    print('\n下次运行分析时会自动加载更新的词典！')

if __name__ == '__main__':
    main()
