import matplotlib.pyplot as plt
import pandas as pd
import jieba.analyse
import os
import re

# 1. 路径设置
file_path = r'C:\Users\92499\Desktop\AI-try\项目代码\output\AI_Industry_Analysis.md'

if not os.path.exists(file_path):
    print(f"错误：未找到文件：{file_path}")
else:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()


    def generate_smart_focus_analysis(text):
        # A. 提取候选热词（提取较多数量以防遗漏）
        tags = jieba.analyse.extract_tags(text, topK=20, withWeight=True)

        # B. 语义加权补偿：对于出现在“## 核心事件”或“## 趋势”等关键位置的词给予额外权重
        # 提取报告中的标题内容作为权重加成区
        headers = "".join(re.findall(r'#+\s+(.*)', text))

        raw_scores = {}
        for word, weight in tags:
            # 基础权重 (TF-IDF)
            final_weight = weight

            # 补偿 1：如果词语出现在标题中，权重 +50%
            if word in headers:
                final_weight *= 1.5

            # 补偿 2：行业敏感词手动微调（解决你说的频次低但重要的问题）
            industry_boost = {
                "推理": 1.3, "成本": 1.4, "国产": 1.2, "安全": 1.2, "智能体": 1.3
            }
            final_weight *= industry_boost.get(word, 1.0)

            raw_scores[word] = final_weight

        # C. 归一化到 1-5 分制，并人为拉开差距
        if not raw_scores: return {}

        sorted_items = sorted(raw_scores.items(), key=lambda x: x[1], reverse=True)[:10]
        max_val = sorted_items[0][1]
        min_val = sorted_items[-1][1]

        # 使用线性拉伸公式，确保分数分布在 2.5 - 5.0 之间，避免都是 1 分
        final_scores = {}
        for word, val in sorted_items:
            # 映射公式：((当前值 - 最小值) / (最大值 - 最小值)) * (目标最大-目标最小) + 目标最小
            if max_val == min_val:
                score = 4.0
            else:
                score = ((val - min_val) / (max_val - min_val)) * 2.5 + 2.5
            final_scores[word] = round(score, 1)

        return final_scores


    # 2. 执行解析
    scores = generate_smart_focus_analysis(content)
    df = pd.DataFrame(list(scores.items()), columns=["核心领域", "战略分值"]).sort_values(by="战略分值")

    # 3. 绘图
    plt.rcParams['font.sans-serif'] = ['SimHei']
    plt.rcParams['axes.unicode_minus'] = False

    plt.figure(figsize=(10, 6))
    # 使用渐变色
    colors = plt.cm.GnBu(df["战略分值"] / 5.5)

    bars = plt.barh(df["核心领域"], df["战略分值"], color=colors, edgecolor='#333333', height=0.6)

    for bar in bars:
        plt.text(bar.get_width() + 0.1, bar.get_y() + bar.get_height() / 2,
                 f'{bar.get_width()}', va='center', fontweight='bold')

    plt.title("AI 行业报告热点深度量化分析 (语义权重补偿版)", fontsize=14, pad=20)
    plt.xlabel("战略关注权重 (1.0 - 5.0)")
    plt.xlim(0, 6)
    plt.grid(axis='x', linestyle=':', alpha=0.5)
    plt.tight_layout()

    plt.show()