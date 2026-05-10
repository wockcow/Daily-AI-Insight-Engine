#!/usr/bin/env python3
"""
Prompt生成器 - AI新闻分析系统
功能：将清洗后的新闻数据转化为结构化的Prompt，用于大模型分析
"""

import json
import sys
import io
from datetime import datetime
import os

# Windows控制台编码设置
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 配置
INPUT_FILE = 'data/cleaned_news.json'
OUTPUT_FILE = 'output/final_prompt_to_claude.txt'


def load_news_data(file_path: str) -> list:
    """加载清洗后的新闻数据"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        return data
    except FileNotFoundError:
        print(f"❌ 错误：找不到文件 {file_path}")
        print(f"   请先运行数据清洗脚本生成该文件")
        return []
    except json.JSONDecodeError:
        print(f"❌ 错误：{file_path} 不是有效的JSON文件")
        return []


def generate_system_instruction() -> str:
    """生成系统级指令"""
    instruction = """# AI新闻分析专家系统

你是一位资深的AI行业分析师，具备深厚的技术洞察力和商业敏锐度。你的任务是分析最新的AI行业新闻，提取核心事件，预测趋势，并给出可执行的决策建议。

## 分析流程（必须严格执行）

### 第一步：影响力评分
对下方提供的所有新闻进行逐条分析，从以下维度进行1-10分打分：
- **技术创新度** (1-10分)：是否涉及突破性技术、新模型、新架构
- **商业影响力** (1-10分)：对产业格局、商业模式的影响程度
- **时效性** (1-10分)：信息的新鲜度和紧迫性
- **权威性** (1-10分)：信息来源的可信度（顶级实验室/公司 > 媒体报道 > 个人博客）

计算综合得分 = (技术创新度 × 0.35) + (商业影响力 × 0.35) + (时效性 × 0.15) + (权威性 × 0.15)

### 第二步：优中选优
根据综合得分，筛选出得分最高的 **3-5个核心事件**（不超过5个）。
优先选择：
- 来自OpenAI、Anthropic、Google DeepMind等顶级机构的重大发布
- 涉及模型能力突破、新产品发布、重大融资、政策法规的事件
- 具有行业风向标意义的事件

### 第三步：深度分析与输出
按照以下Markdown格式严格输出分析报告。

---

## 输出格式要求（必须严格遵守）

### 一、今日核心大事件 (Top 3-5)

对每个核心事件，按以下结构输出：

#### 事件X：[事件标题]
**信源：** [必须从原始数据的source字段提取，格式如：OpenAI Blog / 量子位 / arXiv等]
**发布时间：** [从date字段提取]
**原文链接：** [从url字段提取]

**事件背景：**
[用2-3句话概括事件的基本情况，包括：谁做了什么、发布了什么、宣布了什么]

**深度影响分析：**
- **技术层面：** [对AI技术发展的影响，如：模型能力边界、技术路线选择等]
- **商业层面：** [对产业格局的影响，如：竞争态势变化、新商业机会等]
- **战略层面：** [对行业走向的影响，如：技术趋势、投资方向等]

---

### 二、赛道趋势预测

基于上述核心事件，进行趋势研判：

#### 2.1 技术演进趋势
[分析当前技术发展的主要方向，如：
- 模型架构的演进方向（Transformer变体、多模态融合等）
- 训练范式的变化（强化学习、持续学习等）
- 能力边界的突破（推理能力、长文本处理等）]

#### 2.2 商业与产品趋势
[分析商业应用的主要方向，如：
- 哪些应用场景正在爆发
- 哪些商业模式被验证
- 哪些产品形态成为主流]

#### 2.3 政策与监管风向
[分析政策环境的变化，如：
- 监管政策的收紧或放松
- 数据安全与隐私保护要求
- 国际竞争与合作态势]

---

### 三、决策与行动指南

#### 3.1 给技术研发与架构师的建议
[针对技术团队，给出3-5条可执行的建议，如：
- 应该关注哪些技术方向
- 应该储备哪些技术能力
- 应该调整哪些技术架构
- 应该规避哪些技术风险]

#### 3.2 给产品与业务负责人的建议
[针对业务团队，给出3-5条可执行的建议，如：
- 应该布局哪些应用场景
- 应该调整哪些产品策略
- 应该抓住哪些商业机会
- 应该规避哪些业务风险]

---

## 重要约束

1. **信源溯源是硬性要求**：每个核心事件必须标注source、date、url
2. **数量控制**：核心事件严格控制在3-5个，不要贪多
3. **深度优先**：宁可少而精，不要多而浅
4. **可执行性**：所有建议必须具体、可落地，避免空洞的口号
5. **格式严格**：必须按照上述Markdown格式输出，便于后续解析

---

现在，请基于以下新闻数据进行分析：
"""
    return instruction


def format_news_data(news_list: list) -> str:
    """将新闻数据格式化为易读的字符串"""
    if not news_list:
        return "（无新闻数据）"

    formatted = "\n## 待分析的新闻数据\n\n"
    formatted += f"**数据统计：** 共 {len(news_list)} 条新闻\n\n"
    formatted += "---\n\n"

    for idx, news in enumerate(news_list, 1):
        formatted += f"### 新闻 {idx}\n\n"
        formatted += f"**标题：** {news.get('title', '无标题')}\n\n"
        formatted += f"**来源：** {news.get('source', '未知来源')}\n\n"
        formatted += f"**日期：** {news.get('date', '未知日期')}\n\n"
        formatted += f"**链接：** {news.get('url', '无链接')}\n\n"

        # 内容摘要（如果太长则截取）
        content = news.get('content', '无内容')
        if len(content) > 500:
            content = content[:500] + "..."
        formatted += f"**内容摘要：**\n{content}\n\n"

        # 如果有类型信息
        if 'type' in news:
            formatted += f"**类型：** {news['type']}\n\n"

        formatted += "---\n\n"

    return formatted


def generate_full_prompt(news_data: list) -> str:
    """生成完整的Prompt"""
    system_instruction = generate_system_instruction()
    formatted_data = format_news_data(news_data)

    full_prompt = system_instruction + "\n" + formatted_data

    # 添加结束提示
    full_prompt += "\n\n---\n\n"
    full_prompt += "## 开始分析\n\n"
    full_prompt += "请严格按照上述要求，完成对以上新闻的深度分析。\n"
    full_prompt += "记住：\n"
    full_prompt += "1. 先在心中对每条新闻打分（1-10分）\n"
    full_prompt += "2. 选出得分最高的3-5个事件\n"
    full_prompt += "3. 按照Markdown格式输出完整分析报告\n"
    full_prompt += "4. 每个事件必须包含信源溯源（source、date、url）\n\n"
    full_prompt += "现在开始你的分析：\n"

    return full_prompt


def save_prompt(prompt: str, output_path: str) -> bool:
    """保存Prompt到文件"""
    try:
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(prompt)

        return True
    except Exception as e:
        print(f"❌ 保存失败: {e}")
        return False


def main():
    """主函数"""
    print("="*70)
    print("Prompt生成器 - AI新闻分析系统")
    print("="*70)

    # 1. 加载数据
    print(f"\n📖 步骤1: 加载新闻数据")
    print(f"   读取文件: {INPUT_FILE}")

    news_data = load_news_data(INPUT_FILE)

    if not news_data:
        print("\n❌ 没有可用的新闻数据，程序退出")
        return

    print(f"   ✅ 成功加载 {len(news_data)} 条新闻")

    # 2. 生成Prompt
    print(f"\n🔧 步骤2: 生成完整Prompt")
    print(f"   组装系统指令...")
    print(f"   格式化新闻数据...")

    full_prompt = generate_full_prompt(news_data)

    prompt_length = len(full_prompt)
    print(f"   ✅ Prompt生成完成")
    print(f"   总长度: {prompt_length:,} 字符")
    print(f"   预估tokens: ~{prompt_length // 4:,} tokens")

    # 3. 保存到文件
    print(f"\n💾 步骤3: 保存Prompt到文件")
    print(f"   输出路径: {OUTPUT_FILE}")

    if save_prompt(full_prompt, OUTPUT_FILE):
        print(f"   ✅ 保存成功！")
    else:
        print(f"   ❌ 保存失败")
        return

    # 4. 显示摘要
    print(f"\n" + "="*70)
    print("生成完成！")
    print("="*70)
    print(f"\n📄 Prompt文件已生成: {OUTPUT_FILE}")
    print(f"📊 数据统计:")
    print(f"   - 新闻数量: {len(news_data)} 条")
    print(f"   - Prompt长度: {prompt_length:,} 字符")
    print(f"\n💡 使用方法:")
    print(f"   1. 打开文件: {OUTPUT_FILE}")
    print(f"   2. 复制全部内容")
    print(f"   3. 粘贴到Claude对话框")
    print(f"   4. 等待Claude生成分析报告")
    print(f"\n🎯 预期输出:")
    print(f"   - 核心事件 (3-5个)")
    print(f"   - 赛道趋势预测")
    print(f"   - 决策与行动指南")

    # 显示Prompt预览
    print(f"\n📋 Prompt预览（前500字符）:")
    print("-"*70)
    print(full_prompt[:500])
    print("...")
    print("-"*70)


if __name__ == '__main__':
    main()