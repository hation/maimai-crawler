#!/usr/bin/env python3
import sqlite3
import jieba
import jieba.analyse
from collections import Counter, defaultdict
from datetime import datetime
import re
import json

def load_sentiment_dict():
    positive_words = {
        '好', '优秀', '厉害', '棒', '强', '不错', '可以', '成功', '稳定', '高薪',
        '喜欢', '开心', '快乐', '满意', '惊喜', '推荐', '感谢', '幸福', '机会',
        '希望', '未来', '成长', '进步', '提升', '收获', '靠谱', '福利', '待遇',
        '内推', 'offer', '入职', '晋升', '涨薪', '加薪', 'N+1', '赔偿'
    }
    negative_words = {
        '裁员', '优化', '失业', '被裁', '焦虑', '压力', '累', '崩溃', '失望',
        '后悔', '吐槽', '坑', '恶心', '卷', '内卷', '996', '加班', '降薪',
        '拖欠', '裁员潮', '毕业', '失业金', '危机', '瓶颈', '迷茫', '担心',
        '害怕', '难受', '痛苦', '心酸', '卑微', '难', '困难', '不容易'
    }
    return positive_words, negative_words

def analyze_sentiment(text, positive_words, negative_words):
    words = jieba.lcut(text)
    pos_count = sum(1 for w in words if w in positive_words)
    neg_count = sum(1 for w in words if w in negative_words)
    
    total = pos_count + neg_count
    if total == 0:
        return 'neutral', 0.5
    
    pos_ratio = pos_count / total
    if pos_ratio > 0.6:
        return 'positive', pos_ratio
    elif pos_ratio < 0.4:
        return 'negative', pos_ratio
    else:
        return 'neutral', pos_ratio

def extract_company_data():
    companies = {
        '互联网': ['字节', '抖音', '腾讯', '阿里', '百度', '美团', '京东', '拼多多', '快手', 'B站', '网易', '小米', '滴滴', '蚂蚁'],
        '科技硬件': ['华为', '小米', '荣耀', 'OPPO', 'vivo', '联想', '大疆', '长鑫', '中芯'],
        '金融': ['银行', '券商', '基金', '投行', '中金', '中信', '华泰'],
        '游戏': ['米哈游', '腾讯游戏', '网易游戏', '完美世界', '莉莉丝', '叠纸', '鹰角'],
        'AI': ['AI', '大模型', 'OpenAI', '智谱', '月之暗面', 'MiniMax', '百川', '零一'],
        '新能源': ['蔚来', '小鹏', '理想', '比亚迪', '宁德时代', '特斯拉'],
        '传统企业': ['国企', '央企', '银行', '石油', '电网', '运营商', '移动', '联通', '电信']
    }
    return companies

def extract_job_roles():
    return {
        '技术': ['开发', '程序员', '算法', '后端', '前端', '客户端', '测试', '运维', 'DBA', '架构师', '工程师'],
        '产品': ['产品经理', 'PM', '产品运营', '需求', '策划'],
        '运营': ['运营', '用户运营', '内容运营', '活动运营', '电商运营'],
        '设计': ['设计师', 'UI', 'UX', '交互', '视觉', '美工'],
        '市场': ['市场', '营销', '品牌', '公关', '商务', '销售'],
        '人事': ['HR', '人事', '招聘', '人力资源', '薪酬', '绩效'],
        '行政': ['行政', '前台', '文员', '秘书', '助理'],
        '财务': ['财务', '会计', '审计', '税务', '出纳'],
        '管理': ['总监', '经理', '主管', '负责人', 'TL', '管理']
    }

def deep_analyze():
    conn = sqlite3.connect('maimai_posts.db')
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    today = datetime.now().strftime('%Y-%m-%d')
    
    c.execute('SELECT content, author, author_title, likes, comments FROM posts WHERE crawl_date = ?', (today,))
    posts = c.fetchall()
    
    if not posts:
        c.execute('SELECT content, author, author_title, likes, comments FROM posts ORDER BY id DESC LIMIT 300')
        posts = c.fetchall()
    
    print('=' * 100)
    print(f'🔍 脉脉社区深度分析报告 - {today}')
    print('=' * 100)
    print(f'📊 分析样本: {len(posts)} 条帖子')
    print()
    
    all_content = ' '.join([p['content'] for p in posts if p['content']])
    all_titles = ' '.join([p['author_title'] or '' for p in posts])
    all_text = all_content + ' ' + all_titles
    
    print('📌 【一、情感倾向分析】')
    print('-' * 100)
    positive_words, negative_words = load_sentiment_dict()
    
    sentiments = []
    sentiment_ratios = []
    for p in posts:
        if p['content']:
            sentiment, ratio = analyze_sentiment(p['content'], positive_words, negative_words)
            sentiments.append(sentiment)
            sentiment_ratios.append((sentiment, ratio, p['content'][:50], p['likes'], p['comments']))
    
    sent_count = Counter(sentiments)
    total = len(sentiments)
    
    print(f'  整体情绪分布:')
    for sent, count in sent_count.items():
        pct = count / total * 100
        bar = '█' * int(pct / 2)
        label = '😊 正面' if sent == 'positive' else '😢 负面' if sent == 'negative' else '😐 中性'
        print(f'  {label}: {count:3d}条 ({pct:5.1f}%) {bar}')
    
    print()
    print(f'  💡 情绪洞察:')
    avg_sent = sent_count.get('positive', 0) - sent_count.get('negative', 0)
    if avg_sent > 50:
        print(f'     📈 整体偏积极乐观，大家对前景信心较足')
    elif avg_sent < -50:
        print(f'     📉 整体偏焦虑担忧，职场压力较大')
    else:
        print(f'     ➖ 情绪相对中性，理性讨论居多')
    
    high_interaction_posts = sorted(sentiment_ratios, key=lambda x: (x[3] or 0) + (x[4] or 0), reverse=True)[:5]
    print()
    print(f'  🔥 高互动情绪化帖子:')
    for i, (sent, ratio, content, likes, comments) in enumerate(high_interaction_posts, 1):
        emoji = '😊' if sent == 'positive' else '😢' if sent == 'negative' else '😐'
        print(f'  {i}. {emoji} 互动{likes + comments}次: {content}...')
    print()
    
    print('📌 【二、行业分布分析】')
    print('-' * 100)
    companies = extract_company_data()
    industry_counts = {}
    for industry, comps in companies.items():
        count = 0
        for comp in comps:
            count += len(re.findall(re.escape(comp), all_text, re.IGNORECASE))
        if count > 0:
            industry_counts[industry] = count
    
    sorted_industries = sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)
    max_count = max(industry_counts.values()) if industry_counts else 1
    
    print(f'  讨论热度最高的行业领域:')
    for i, (industry, count) in enumerate(sorted_industries, 1):
        pct = count / max_count * 100
        bar = '█' * int(pct / 5)
        print(f'  {i:2d}. {industry:<12} {count:3d}次 {bar}')
    
    print()
    print(f'  💡 行业洞察:')
    if sorted_industries:
        top3 = [x[0] for x in sorted_industries[:3]]
        print(f'     今日最热话题集中在 {"、".join(top3)} 领域')
        if '互联网' in top3:
            print(f'     互联网大厂仍是讨论焦点，裁员、HC、薪资是核心话题')
    print()
    
    print('📌 【三、岗位角色分析】')
    print('-' * 100)
    roles = extract_job_roles()
    role_counts = {}
    for role, keywords in roles.items():
        count = 0
        for kw in keywords:
            count += len(re.findall(re.escape(kw), all_text, re.IGNORECASE))
        if count > 0:
            role_counts[role] = count
    
    sorted_roles = sorted(role_counts.items(), key=lambda x: x[1], reverse=True)
    max_role = max(role_counts.values()) if role_counts else 1
    
    print(f'  涉及岗位角色分布:')
    for i, (role, count) in enumerate(sorted_roles, 1):
        pct = count / max_role * 100
        bar = '█' * int(pct / 5)
        print(f'  {i:2d}. {role:<8} {count:3d}次 {bar}')
    
    print()
    
    print('📌 【四、核心话题聚类】')
    print('-' * 100)
    
    topic_clusters = {
        '裁员失业': ['裁员', '优化', '失业', '被裁', 'N+1', '毕业', '裁员潮', '失业金'],
        '求职面试': ['简历', '面试', '笔试', 'offer', '求职', '找工作', '内推', '春招', '秋招', '校招'],
        '薪资待遇': ['薪资', '工资', '涨薪', '降薪', '年薪', '月薪', '收入', '待遇', '总包', '薪资倒挂'],
        '跳槽选择': ['跳槽', '离职', '选offer', '对比', '去哪家', '接offer', '拒offer'],
        '加班文化': ['加班', '996', '大小周', '摸鱼', '躺平', '卷', '内卷'],
        '公司八卦': ['阿里', '腾讯', '字节', '百度', '美团', '京东', '小米', '脉脉', '高管', '创始人'],
        '职业发展': ['晋升', '成长', '学习', '技能', '职业规划', '35岁', '中年危机', '瓶颈'],
        '生活感悟': ['生活', '人生', '未来', '迷茫', '焦虑', '压力', '朋友', '家人'],
        '情感相亲': ['相亲', '恋爱', '结婚', '对象', '女朋友', '男朋友', '感情'],
        'AI/技术': ['AI', '大模型', 'GPT', '算法', '技术', '程序员', '开发', '架构'],
        '创业投资': ['创业', '投资', '融资', '上市', 'IPO', '股票', '股权', '期权'],
        '房产理财': ['买房', '房子', '房贷', '房价', '理财', '基金', '股票', '存钱'],
    }
    
    cluster_results = {}
    for cluster, keywords in topic_clusters.items():
        count = 0
        for kw in keywords:
            count += len(re.findall(re.escape(kw), all_text, re.IGNORECASE))
        if count > 0:
            cluster_results[cluster] = count
    
    sorted_clusters = sorted(cluster_results.items(), key=lambda x: x[1], reverse=True)
    max_cluster = max(cluster_results.values()) if cluster_results else 1
    
    print(f'  话题热度排名:')
    for i, (cluster, count) in enumerate(sorted_clusters, 1):
        pct = count / max_cluster * 100
        bar = '█' * int(pct / 3)
        hot_emoji = '🔥' if i <= 3 else ' '
        print(f'  {i:2d}. {hot_emoji} {cluster:<12} {count:3d}次 {bar}')
    
    print()
    print(f'  💡 话题洞察:')
    top3_clusters = sorted_clusters[:3]
    for cluster, count in top3_clusters:
        related = topic_clusters[cluster][:5]
        print(f'     ✓ {cluster}: 核心围绕 {"、".join(related)}')
    print()
    
    print('📌 【五、热门关键词共现网络】')
    print('-' * 100)
    
    keywords = jieba.analyse.extract_tags(all_content, topK=30, withWeight=False)
    co_occurrence = defaultdict(lambda: defaultdict(int))
    
    sentences = re.split(r'[。！？；\n]', all_content)
    for sent in sentences:
        words_in_sent = jieba.lcut(sent)
        for i, w1 in enumerate(keywords[:15]):
            if w1 in words_in_sent:
                for w2 in keywords[:15]:
                    if w2 in words_in_sent and w1 != w2:
                        co_occurrence[w1][w2] += 1
    
    print(f'  强关联关键词对 (共现>5次):')
    pairs = []
    for w1, related in co_occurrence.items():
        for w2, count in related.items():
            if count > 5 and w1 < w2:
                pairs.append((w1, w2, count))
    
    pairs.sort(key=lambda x: x[2], reverse=True)
    for i, (w1, w2, count) in enumerate(pairs[:10], 1):
        bar = '█' * min(count, 20)
        print(f'  {i:2d}. {w1} ↔ {w2:<10} {count:3d}次 {bar}')
    
    print()
    
    print('📌 【六、作者画像分析】')
    print('-' * 100)
    
    author_titles = [p['author_title'] for p in posts if p['author_title']]
    exp_years = []
    positions = []
    
    for title in author_titles:
        match = re.search(r'(\d+)\s*年\s*[以+]', title)
        if match:
            exp_years.append(int(match.group(1)))
        
        for role in ['总监', '经理', '主管', '负责人', '工程师', '产品经理', '运营', '设计师']:
            if role in title:
                positions.append(role)
                break
    
    if exp_years:
        avg_exp = sum(exp_years) / len(exp_years)
        print(f'  📊 工作年限分布:')
        print(f'     平均工作年限: {avg_exp:.1f}年')
        print(f'     5年以内: {sum(1 for e in exp_years if e < 5)}人')
        print(f'     5-10年: {sum(1 for e in exp_years if 5 <= e < 10)}人')
        print(f'     10年以上: {sum(1 for e in exp_years if e >= 10)}人')
    
    if positions:
        pos_count = Counter(positions).most_common()
        print(f'  💼 职位分布:')
        for pos, count in pos_count[:5]:
            bar = '█' * min(count, 20)
            print(f'     {pos}: {count}人 {bar}')
    
    print()
    
    print('📌 【七、互动数据分析】')
    print('-' * 100)
    
    posts_with_interaction = [(p, (p['likes'] or 0) + (p['comments'] or 0)) for p in posts]
    posts_with_interaction.sort(key=lambda x: x[1], reverse=True)
    
    total_likes = sum(p['likes'] or 0 for p in posts)
    total_comments = sum(p['comments'] or 0 for p in posts)
    
    print(f'  📈 互动概览:')
    print(f'     总点赞数: {total_likes}')
    print(f'     总评论数: {total_comments}')
    print(f'     总互动量: {total_likes + total_comments}')
    print(f'     平均互动: {(total_likes + total_comments) / len(posts):.1f}次/帖')
    print()
    
    print(f'  🔥 TOP 5 高互动帖子:')
    for i, (p, interaction) in enumerate(posts_with_interaction[:5], 1):
        content_preview = p['content'][:80].replace('\n', ' ')
        print(f'  {i}. 互动{interaction:3d}次 | {p["author"]}')
        print(f'     {content_preview}...')
        print()
    
    print('📌 【八、趋势洞察与建议】')
    print('-' * 100)
    
    print(f'  🔮 核心观察:')
    
    if '裁员' in all_content and '优化' in all_content:
        print(f'     ✓ 裁员/优化是今天最热话题，反映出行业整体收缩趋势')
    
    if sent_count.get('negative', 0) > sent_count.get('positive', 0):
        print(f'     ✓ 社区情绪偏焦虑，大家对职业前景普遍担忧')
    
    if 'AI' in all_content or '大模型' in all_content:
        print(f'     ✓ AI/大模型相关讨论持续存在，技术变革受到关注')
    
    if '简历' in all_content or '面试' in all_content:
        print(f'     ✓ 求职面试相关内容多，金三银四或裁员后求职需求旺盛')
    
    if '35' in all_content or '中年' in all_content:
        print(f'     ✓ 35岁中年危机话题反复出现，职场年龄焦虑普遍')
    
    print()
    print(f'  💡 给求职者的建议:')
    print(f'     1. 关注裁员重灾区行业，投递前做好背调')
    print(f'     2. 持续打磨简历，准备好面试，机会留给有准备的人')
    print(f'     3. 关注大厂HC变化，及时抓住内推机会')
    print(f'     4. 多学AI相关技能，提升未来竞争力')
    print()
    
    print('=' * 100)
    print('✅ 深度分析完成！如有需要可针对特定话题做更细粒度的语义分析')
    print('=' * 100)
    
    conn.close()

if __name__ == '__main__':
    deep_analyze()
