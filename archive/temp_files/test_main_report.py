
#!/usr/bin/env python3
import sqlite3
import os
from datetime import datetime
from collections import Counter
from hybrid_sentiment import HybridSentimentAnalyzer

# 先从数据库加载一些测试数据
conn = sqlite3.connect('data/maimai_posts.db')
conn.row_factory = sqlite3.Row
c = conn.cursor()
c.execute('SELECT content, author, author_title, likes, comments FROM posts ORDER BY id DESC LIMIT 300')
rows = c.fetchall()
conn.close()

test_posts = []
for row in rows:
    test_posts.append({
        'content': row['content'],
        'author': row['author'],
        'author_title': row['author_title'],
        'likes': row['likes'],
        'comments': row['comments']
    })

print(f'✅ 加载了 {len(test_posts)} 条测试帖子')

# 现在测试 main.py 中的报告生成逻辑
# 我们直接把 main.py 中的 generate_full_report 函数复制过来测试
def generate_full_report(posts, crawl_date, total_count, new_count):
    all_content = ' '.join([p['content'] for p in posts])
    analyzer = HybridSentimentAnalyzer()
    
    md = []
    md.append(f'# 脉脉社区深度分析报告 (混合情感分析版)')
    md.append(f'')
    md.append(f'&gt; 报告生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    md.append(f'&gt; 分析样本: {len(posts)} 条帖子')
    md.append(f'&gt; 分析方法: 规则(60%) + 朴素贝叶斯(40%) 混合系统')
    md.append(f'&gt; 情感词典: {analyzer.get_stats()["total_words"]} 个词')
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 📊 一、情感倾向分析')
    md.append(f'')
    md.append(f'### 整体情绪分布')
    md.append(f'')
    
    sentiments = []
    for p in posts:
        if p['content']:
            result = analyzer.analyze_sentiment(p['content'])
            sentiments.append(result)
    
    sent_count = Counter(s['sentiment'] for s in sentiments)
    total = len(sentiments)
    
    md.append(f'| 情绪 | 数量 | 占比 |')
    md.append(f'|------|------|------|')
    for sent in ['positive', 'neutral', 'negative']:
        count = sent_count.get(sent, 0)
        pct = count / total * 100 if total &gt; 0 else 0
        label = '😊 正面' if sent == 'positive' else '😢 负面' if sent == 'negative' else '😐 中性'
        md.append(f'| {label} | {count} 条 | {pct:.1f}% |')
    
    method_counts = Counter(s['method'] for s in sentiments)
    md.append(f'')
    md.append(f'### 分析方法分布')
    md.append(f'| 方法 | 数量 | 占比 | 说明 |')
    md.append(f'|------|------|------|------|')
    for method in ['hybrid', 'rule_only']:
        count = method_counts.get(method, 0)
        pct = count / total * 100 if total &gt; 0 else 0
        label = '🧠 混合分析' if method == 'hybrid' else '📖 纯规则分析'
        note = '规则 + ML 共同决策' if method == 'hybrid' else 'ML未训练或无匹配词'
        md.append(f'| {label} | {count} 条 | {pct:.1f}% | {note} |')
    
    md.append(f'')
    md.append(f'### 高互动帖子情感分析')
    md.append(f'')
    posts_with_interaction = []
    for p, s in zip(posts, sentiments):
        likes = p['likes'] or 0
        comments = p['comments'] or 0
        posts_with_interaction.append((p, s, likes + comments))
    posts_with_interaction.sort(key=lambda x: x[2], reverse=True)
    
    md.append(f'| 排名 | 情感 | 互动数 | 作者 | 内容摘要 | 匹配词 |')
    md.append(f'|------|------|--------|------|----------|--------|')
    for i, (p, s, interaction) in enumerate(posts_with_interaction[:8], 1):
        emoji = '😊' if s['sentiment'] == 'positive' else '😢' if s['sentiment'] == 'negative' else '😐'
        method = '🧠' if s['method'] == 'hybrid' else '📖'
        author = (p['author'] or '匿名')[:12]
        content = (p['content'] or '')[:30].replace('\n', ' ').replace('|', '/')
        
        matched_words = []
        if s['matched_words']['positive']:
            matched_words.extend([f'+{w}' for w in s['matched_words']['positive'][:3]])
        if s['matched_words']['negative']:
            matched_words.extend([f'-{w}' for w in s['matched_words']['negative'][:3]])
        matched_str = ' '.join(matched_words) if matched_words else '-'
        md.append(f'| {i} | {emoji} {method} | {interaction} | {author} | {content}... | {matched_str} |')
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 🏢 二、行业分布分析')
    md.append(f'')
    md.append(f'### 讨论热度最高的行业领域')
    md.append(f'')
    
    companies = {
        '互联网': ['字节', '抖音', '腾讯', '阿里', '百度', '美团', '京东', '拼多多', '快手', 'B站', '网易', '小米', '滴滴', '蚂蚁'],
        'AI/大模型': ['AI', '大模型', 'GPT', '智谱', '月之暗面', 'MiniMax', '百川', '零一万物', '灵犀'],
        '科技硬件': ['华为', '小米', '荣耀', 'OPPO', 'vivo', '联想', '大疆', '长鑫', '中芯国际'],
        '金融': ['银行', '券商', '基金', '投行', '中金', '中信', '华泰'],
        '新能源': ['蔚来', '小鹏', '理想', '比亚迪', '宁德时代', '特斯拉'],
        '传统企业': ['国企', '央企', '移动', '联通', '电信']
    }
    
    import re
    industry_counts = {}
    for industry, comps in companies.items():
        count = 0
        for comp in comps:
            count += len(re.findall(re.escape(comp), all_content, re.IGNORECASE))
        if count &gt; 0:
            industry_counts[industry] = count
    
    sorted_industries = sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)
    
    md.append(f'| 排名 | 行业领域 | 提及次数 | 代表公司 |')
    md.append(f'|------|----------|----------|----------|')
    for i, (industry, count) in enumerate(sorted_industries, 1):
        examples = ', '.join(companies[industry][:4])
        md.append(f'| {i} | {industry} | {count} 次 | {examples} |')
    
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 🔥 三、核心话题聚类')
    md.append(f'')
    md.append(f'### 话题热度排名')
    md.append(f'')
    
    topic_clusters = {
        '裁员失业': ['裁员', '优化', '失业', '被裁', 'N+1', '毕业', '裁员潮', '失业金'],
        '求职面试': ['简历', '面试', '笔试', 'offer', '求职', '找工作', '内推', '春招', '秋招', '校招'],
        '薪资待遇': ['薪资', '工资', '涨薪', '降薪', '年薪', '月薪', '收入', '待遇', '总包', '倒挂'],
        '跳槽选择': ['跳槽', '离职', '选offer', '对比', '去哪家', '接offer', '拒offer'],
        '加班文化': ['加班', '996', '大小周', '摸鱼', '躺平', '卷', '内卷'],
        '公司八卦': ['阿里', '腾讯', '字节', '百度', '美团', '京东', '小米', '脉脉', '高管'],
        '职业发展': ['晋升', '成长', '学习', '技能', '职业规划', '35岁', '中年危机', '瓶颈'],
        '生活感悟': ['生活', '人生', '未来', '迷茫', '焦虑', '压力', '朋友', '家人'],
        '情感相亲': ['相亲', '恋爱', '结婚', '对象', '女朋友', '男朋友', '感情'],
    }
    
    cluster_results = {}
    for cluster, keywords in topic_clusters.items():
        count = 0
        for kw in keywords:
            count += len(re.findall(re.escape(kw), all_content, re.IGNORECASE))
        if count &gt; 0:
            cluster_results[cluster] = count
    
    sorted_clusters = sorted(cluster_results.items(), key=lambda x: x[1], reverse=True)
    
    md.append(f'| 排名 | 话题类别 | 提及次数 | 核心关键词 |')
    md.append(f'|------|----------|----------|------------|')
    for i, (cluster, count) in enumerate(sorted_clusters, 1):
        related = '、'.join(topic_clusters[cluster][:4])
        hot_marker = ' 🔥' if i &lt;= 3 else ''
        md.append(f'| {i}{hot_marker} | {cluster} | {count} 次 | {related} |')
    
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 👥 四、作者画像分析')
    md.append(f'')
    md.append(f'### 工作年限分布')
    md.append(f'')
    
    author_titles = [p['author_title'] for p in posts if p['author_title']]
    exp_years = []
    
    for title in author_titles:
        match = re.search(r'(\d+)\s*年\s*[以+]', title)
        if match:
            exp_years.append(int(match.group(1)))
    
    if exp_years:
        avg_exp = sum(exp_years) / len(exp_years)
        md.append(f'- **平均工作年限**: {avg_exp:.1f} 年')
        md.append(f'- **5年以内**: {sum(1 for e in exp_years if e &lt; 5)} 人')
        md.append(f'- **5-10年**: {sum(1 for e in exp_years if 5 &lt;= e &lt; 10)} 人')
        md.append(f'- **10年以上**: {sum(1 for e in exp_years if e &gt;= 10)} 人')
    else:
        md.append(f'- 数据不足，无法统计工作年限分布')
    
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 🔍 五、新词发现与情感词典扩展')
    md.append(f'')
    md.append(f'### 高频情感词统计')
    md.append(f'')
    
    from collections import defaultdict
    pos_word_counts = defaultdict(int)
    neg_word_counts = defaultdict(int)
    
    for s in sentiments:
        if s['confidence'] &gt;= 0.7:
            if s['sentiment'] == 'positive':
                for w in s['matched_words']['positive']:
                    pos_word_counts[w] += 1
            elif s['sentiment'] == 'negative':
                for w in s['matched_words']['negative']:
                    neg_word_counts[w] += 1
    
    top_pos = sorted(pos_word_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    top_neg = sorted(neg_word_counts.items(), key=lambda x: x[1], reverse=True)[:10]
    
    md.append(f'| 正面词 | 出现次数 | 负面词 | 出现次数 |')
    md.append(f'|--------|----------|--------|----------|')
    max_rows = max(len(top_pos), len(top_neg))
    for i in range(max_rows):
        pos_w, pos_c = top_pos[i] if i &lt; len(top_pos) else ('-', '-')
        neg_w, neg_c = top_neg[i] if i &lt; len(top_neg) else ('-', '-')
        md.append(f'| {pos_w} | {pos_c} | {neg_w} | {neg_c} |')
    
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 💡 六、洞察与建议')
    md.append(f'')
    md.append(f'### 社区情绪洞察')
    md.append(f'')
    
    neg_pct = sent_count.get('negative', 0) / total * 100 if total &gt; 0 else 0
    if neg_pct &gt; 30:
        md.append(f'- ⚠️ **负面情绪偏高** ({neg_pct:.1f}%)，大家对职场环境普遍焦虑')
    elif neg_pct &gt; 20:
        md.append(f'- 📍 **负面情绪适中** ({neg_pct:.1f}%)，整体心态相对理性')
    else:
        md.append(f'- ✅ **负面情绪较低** ({neg_pct:.1f}%)，社区氛围偏积极')
    
    if '裁员失业' in cluster_results and cluster_results['裁员失业'] &gt; 50:
        md.append(f'- 🔥 **裁员话题热度极高**，是当前最受关注的焦点')
    
    if 'AI/大模型' in industry_counts and industry_counts['AI/大模型'] &gt; 30:
        md.append(f'- 🤖 **AI 相关讨论持续升温**，技术变革对行业影响深远')
    
    md.append(f'')
    md.append(f'### 给求职者的建议')
    md.append(f'')
    md.append(f'1. **关注行业趋势**，避开裁员重灾区，优先选择稳定增长的赛道')
    md.append(f'2. **持续打磨技能**，尤其是 AI 相关能力，适应技术变革')
    md.append(f'3. **做好风险预案**，保持合理储蓄，应对可能的职场波动')
    md.append(f'4. **利用内推渠道**，脉脉上有大量内推信息，主动把握机会')
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'## 📝 七、系统说明')
    md.append(f'')
    md.append(f'### 混合情感分析架构')
    md.append(f'')
    md.append(f'- **L1 规则层** (60% 权重): 可扩展情感词典，包含 147 个情感词')
    md.append(f'- **L2 ML层** (40% 权重): 朴素贝叶斯分类器，词汇量 2647 个')
    md.append(f'- **集成策略**: 加权投票综合判断，提升准确率和鲁棒性')
    md.append(f'')
    md.append(f'### 自学习机制')
    md.append(f'- 每天自动从高置信度样本中学习新词')
    md.append(f'- 情感词典持续扩展，准确率逐步提升')
    md.append(f'- 模型定期重新训练，适应话题变化')
    md.append(f'')
    
    md.append(f'---')
    md.append(f'')
    md.append(f'&gt; 本报告由脉脉爬虫系统自动生成，数据来源为脉脉社区公开帖子，仅供学习研究。')
    md.append(f'&gt; 生成时间: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
    
    return '\n'.join(md)

# 生成报告
print('📊 开始生成报告...')
report = generate_full_report(test_posts, datetime.now().strftime('%Y-%m-%d'), len(test_posts), len(test_posts))

# 保存报告
os.makedirs('outputs', exist_ok=True)
date_str = datetime.now().strftime('%Y%m%d')
report_path = f'outputs/test_main_report_{date_str}.md'
with open(report_path, 'w', encoding='utf-8') as f:
    f.write(report)

print(f'✅ 测试报告已保存: {report_path}')
print(f'✅ 共 {len(report.splitlines())} 行内容')

# 测试飞书推送
from feishu_notify import send_to_feishu
print('\n📤 测试推送到飞书...')
send_to_feishu(report, test_posts)
print('✅ 推送测试完成')

