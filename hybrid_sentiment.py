#!/usr/bin/env python3
import sqlite3
import jieba
import jieba.analyse
from collections import Counter, defaultdict
from datetime import datetime
import re
import json
import os
import math

class HybridSentimentAnalyzer:
    def __init__(self, dict_path='outputs/sentiment_dict.json', model_path='outputs/sentiment_model.json'):
        self.dict_path = dict_path
        self.model_path = model_path
        import os
        os.makedirs(os.path.dirname(dict_path) if os.path.dirname(dict_path) else '.', exist_ok=True)
        self.positive_words = set()
        self.negative_words = set()
        self.word_log_prob = {'pos': defaultdict(float), 'neg': defaultdict(float)}
        self.class_log_prior = {'pos': 0.0, 'neg': 0.0}
        self.vocab = set()
        self.is_trained = False
        self.load_dict()
        self.load_model()
    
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
    
    def train_model(self, posts_data):
        pos_docs = []
        neg_docs = []
        
        for post in posts_data:
            result = self._rule_based_analyze(post)
            if result['confidence'] >= 0.85:
                words = jieba.lcut(post)
                if result['sentiment'] == 'positive':
                    pos_docs.append(words)
                elif result['sentiment'] == 'negative':
                    neg_docs.append(words)
        
        total_docs = len(pos_docs) + len(neg_docs)
        if total_docs == 0:
            print('  ⚠️ 没有足够的高置信度样本用于训练')
            return False
        
        print(f'  训练样本: 正面 {len(pos_docs)} 条, 负面 {len(neg_docs)} 条')
        
        self.class_log_prior['pos'] = math.log(len(pos_docs) / total_docs)
        self.class_log_prior['neg'] = math.log(len(neg_docs) / total_docs)
        
        pos_word_counts = defaultdict(int)
        neg_word_counts = defaultdict(int)
        
        for words in pos_docs:
            for word in words:
                if len(word) >= 2:
                    pos_word_counts[word] += 1
                    self.vocab.add(word)
        
        for words in neg_docs:
            for word in words:
                if len(word) >= 2:
                    neg_word_counts[word] += 1
                    self.vocab.add(word)
        
        vocab_size = len(self.vocab)
        pos_total = sum(pos_word_counts.values()) + vocab_size
        neg_total = sum(neg_word_counts.values()) + vocab_size
        
        for word in self.vocab:
            self.word_log_prob['pos'][word] = math.log((pos_word_counts[word] + 1) / pos_total)
            self.word_log_prob['neg'][word] = math.log((neg_word_counts[word] + 1) / neg_total)
        
        self.is_trained = True
        self.save_model()
        return True
    
    def save_model(self):
        data = {
            'class_log_prior': dict(self.class_log_prior),
            'word_log_prob': {
                'pos': dict(self.word_log_prob['pos']),
                'neg': dict(self.word_log_prob['neg'])
            },
            'vocab': list(self.vocab),
            'is_trained': self.is_trained,
            'trained_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
        with open(self.model_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.class_log_prior = data.get('class_log_prior', {'pos': 0, 'neg': 0})
                self.word_log_prob['pos'] = defaultdict(float, data.get('word_log_prob', {}).get('pos', {}))
                self.word_log_prob['neg'] = defaultdict(float, data.get('word_log_prob', {}).get('neg', {}))
                self.vocab = set(data.get('vocab', []))
                self.is_trained = data.get('is_trained', False)
    
    def _rule_based_analyze(self, text):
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
            'matched_words': {
                'positive': [w for w in words if w in self.positive_words],
                'negative': [w for w in words if w in self.negative_words]
            }
        }
    
    def _ml_based_analyze(self, text):
        if not self.is_trained:
            return None
        
        words = jieba.lcut(text)
        words = [w for w in words if len(w) >= 2]
        
        if not words:
            return None
        
        pos_score = self.class_log_prior['pos']
        neg_score = self.class_log_prior['neg']
        
        for word in words:
            if word in self.vocab:
                pos_score += self.word_log_prob['pos'][word]
                neg_score += self.word_log_prob['neg'][word]
        
        total = pos_score + neg_score
        if total == 0:
            pos_prob = 0.5
        else:
            pos_prob = pos_score / total if total != 0 else 0.5
        
        if pos_prob > 0.55:
            sentiment = 'positive'
            confidence = pos_prob
        elif pos_prob < 0.45:
            sentiment = 'negative'
            confidence = 1 - pos_prob
        else:
            sentiment = 'neutral'
            confidence = 0.5
        
        return {
            'sentiment': sentiment,
            'confidence': confidence,
            'pos_score': pos_score,
            'neg_score': neg_score
        }
    
    def analyze_sentiment(self, text, rule_weight=0.6, ml_weight=0.4):
        rule_result = self._rule_based_analyze(text)
        ml_result = self._ml_based_analyze(text)
        
        if ml_result is None:
            return {
                **rule_result,
                'method': 'rule_only',
                'rule_confidence': rule_result['confidence'],
                'ml_confidence': None,
                'hybrid_confidence': rule_result['confidence']
            }
        
        rule_sentiment_value = {'positive': 1, 'neutral': 0, 'negative': -1}[rule_result['sentiment']]
        ml_sentiment_value = {'positive': 1, 'neutral': 0, 'negative': -1}[ml_result['sentiment']]
        
        hybrid_value = (rule_sentiment_value * rule_weight + ml_sentiment_value * ml_weight)
        
        if hybrid_value > 0.2:
            final_sentiment = 'positive'
        elif hybrid_value < -0.2:
            final_sentiment = 'negative'
        else:
            final_sentiment = 'neutral'
        
        hybrid_confidence = (
            rule_result['confidence'] * rule_weight +
            ml_result['confidence'] * ml_weight
        )
        
        return {
            'sentiment': final_sentiment,
            'confidence': hybrid_confidence,
            'method': 'hybrid',
            'rule_result': rule_result['sentiment'],
            'rule_confidence': rule_result['confidence'],
            'ml_result': ml_result['sentiment'],
            'ml_confidence': ml_result['confidence'],
            'pos_count': rule_result['pos_count'],
            'neg_count': rule_result['neg_count'],
            'matched_words': rule_result['matched_words']
        }
    
    def discover_and_learn(self, posts_data, auto_add_threshold=0.9):
        print('\n【自动发现并学习新词】')
        
        pos_word_counts = defaultdict(int)
        neg_word_counts = defaultdict(int)
        
        for post in posts_data:
            result = self.analyze_sentiment(post)
            
            if result['confidence'] >= 0.85:
                words = jieba.lcut(post)
                words = [w for w in words if len(w) >= 2]
                
                if result['sentiment'] == 'positive':
                    for word in words:
                        if word not in self.negative_words:
                            pos_word_counts[word] += 1
                elif result['sentiment'] == 'negative':
                    for word in words:
                        if word not in self.positive_words:
                            neg_word_counts[word] += 1
        
        candidates = []
        all_words = set(pos_word_counts.keys()) | set(neg_word_counts.keys())
        
        for word in all_words:
            pos_c = pos_word_counts[word]
            neg_c = neg_word_counts[word]
            total = pos_c + neg_c
            
            if total >= 5:
                pos_ratio = pos_c / total
                if pos_ratio >= auto_add_threshold and word not in self.positive_words:
                    candidates.append(('positive', word, pos_ratio, pos_c))
                elif (1 - pos_ratio) >= auto_add_threshold and word not in self.negative_words:
                    candidates.append(('negative', word, 1 - pos_ratio, neg_c))
        
        candidates.sort(key=lambda x: (x[2], x[3]), reverse=True)
        
        added_pos = []
        added_neg = []
        
        for sentiment, word, ratio, count in candidates:
            if sentiment == 'positive':
                self.positive_words.add(word)
                added_pos.append(word)
            else:
                self.negative_words.add(word)
                added_neg.append(word)
        
        if added_pos:
            print(f'  ✓ 新增正面词: {len(added_pos)} 个')
            for i, w in enumerate(added_pos[:10], 1):
                print(f'    {i}. {w}')
        if added_neg:
            print(f'  ✓ 新增负面词: {len(added_neg)} 个')
            for i, w in enumerate(added_neg[:10], 1):
                print(f'    {i}. {w}')
        
        self.save_dict()
        return added_pos, added_neg
    
    def get_stats(self):
        return {
            'positive_words': len(self.positive_words),
            'negative_words': len(self.negative_words),
            'total_words': len(self.positive_words) + len(self.negative_words),
            'vocab_size': len(self.vocab),
            'is_trained': self.is_trained
        }

def main():
    print('=' * 70)
    print('混合情感分析系统 (规则 + 机器学习)')
    print('=' * 70)
    
    analyzer = HybridSentimentAnalyzer()
    
    stats = analyzer.get_stats()
    print(f'\n初始状态:')
    print(f'  情感词典: {stats["total_words"]} 个词')
    print(f'  ML词汇表: {stats["vocab_size"]} 个词')
    print(f'  模型已训练: {"是 ✓" if stats["is_trained"] else "否 ⚠️"}')
    
    conn = sqlite3.connect('maimai_posts.db')
    c = conn.cursor()
    c.execute('SELECT content FROM posts WHERE content IS NOT NULL LIMIT 300')
    posts = [row[0] for row in c.fetchall()]
    conn.close()
    
    print(f'\n分析样本数: {len(posts)} 条帖子')
    
    if not analyzer.is_trained:
        print(f'\n【步骤 1】训练朴素贝叶斯模型...')
        analyzer.train_model(posts)
    
    print(f'\n【步骤 2】自动学习新词...')
    analyzer.discover_and_learn(posts, auto_add_threshold=0.85)
    
    print(f'\n【步骤 3】混合情感分析测试...')
    test_posts = posts[:10]
    
    sentiment_counts = {'positive': 0, 'neutral': 0, 'negative': 0}
    method_counts = {'rule_only': 0, 'hybrid': 0}
    
    for i, post in enumerate(test_posts, 1):
        result = analyzer.analyze_sentiment(post)
        
        sentiment_counts[result['sentiment']] += 1
        method_counts[result['method']] += 1
        
        emoji = '😊' if result['sentiment'] == 'positive' else '😢' if result['sentiment'] == 'negative' else '😐'
        method_tag = '🧠' if result['method'] == 'hybrid' else '📖'
        
        print(f'\n{i:2d}. {emoji} {result["sentiment"]} (置信度: {result["confidence"]:.1%}) {method_tag}')
        print(f'    规则: {result["rule_result"]} ({result["rule_confidence"]:.1%})')
        if result['ml_confidence']:
            print(f'    ML: {result["ml_result"]} ({result["ml_confidence"]:.1%})')
        if result['matched_words']['positive']:
            print(f'    正面词: {result["matched_words"]["positive"]}')
        if result['matched_words']['negative']:
            print(f'    负面词: {result["matched_words"]["negative"]}')
        print(f'    内容: {post[:60]}...')
    
    print(f'\n【统计结果】')
    print(f'  情感分布: 😊正面 {sentiment_counts["positive"]} | 😐中性 {sentiment_counts["neutral"]} | 😢负面 {sentiment_counts["negative"]}')
    print(f'  分析方法: 🧠混合 {method_counts["hybrid"]} | 📖纯规则 {method_counts["rule_only"]}')
    
    print(f'\n【最终词典状态】')
    stats = analyzer.get_stats()
    print(f'  情感词典: {stats["total_words"]} 个词 (正面: {stats["positive_words"]}, 负面: {stats["negative_words"]})')
    print(f'  ML词汇表: {stats["vocab_size"]} 个词')
    
    print(f'\n词典已保存到: {analyzer.dict_path}')
    print(f'ML模型已保存到: {analyzer.model_path}')
    print(f'\n✅ 混合情感分析系统就绪！下次分析自动生效。')

if __name__ == '__main__':
    main()
