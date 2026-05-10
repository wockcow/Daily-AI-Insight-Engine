# 快速使用指南

## 🎯 目标
生成一份AI新闻深度分析报告，包含核心事件、趋势预测和决策建议。

## ✅ 已完成的工作

1. ✅ 数据抓取脚本：`scripts/extract_ai_news.py`
2. ✅ Prompt生成器：`scripts/prompt_generator.py`
3. ✅ 清洗后的数据：`data/cleaned_news.json` (12条新闻)
4. ✅ 完整的Prompt：`output/final_prompt_to_claude.txt` (393行，9279字符)

## 🚀 下一步操作

### 方法1：使用Claude网页版（推荐）

1. **打开Prompt文件**
   ```bash
   # Windows
   notepad output/final_prompt_to_claude.txt
   
   # 或直接在文件管理器中打开
   ```

2. **复制全部内容**
   - 按 `Ctrl+A` 全选
   - 按 `Ctrl+C` 复制

3. **粘贴到Claude**
   - 访问 https://claude.ai
   - 新建对话
   - 粘贴Prompt（`Ctrl+V`）
   - 发送

4. **保存分析报告**
   - 等待Claude生成完整报告（约1-2分钟）
   - 复制Claude的回复
   - 保存为 `output/analysis_report.md`

### 方法2：使用Claude API（需要API Key）

如果你有Anthropic API Key，可以创建自动化脚本：

```python
import anthropic

client = anthropic.Anthropic(api_key="your-api-key")

with open('output/final_prompt_to_claude.txt', 'r', encoding='utf-8') as f:
    prompt = f.read()

message = client.messages.create(
    model="claude-opus-4-7",
    max_tokens=4096,
    messages=[{"role": "user", "content": prompt}]
)

with open('output/analysis_report.md', 'w', encoding='utf-8') as f:
    f.write(message.content[0].text)
```

## 📊 预期输出示例

Claude将生成类似以下结构的报告：

```markdown
# AI新闻分析报告

## 一、今日核心大事件 (Top 3-5)

### 事件1：OpenAI发布新一代语音模型
**信源：** 量子位
**发布时间：** 2026-05-08
**原文链接：** https://www.qbitai.com/2026/05/414194.html

**事件背景：**
OpenAI推出三款实时语音模型，将GPT-5级推理能力集成到语音交互中...

**深度影响分析：**
- **技术层面：** 语音AI进入新阶段，推理能力大幅提升...
- **商业层面：** 同传翻译成本大幅降低，催生新商业模式...
- **战略层面：** 多模态融合成为主流趋势...

---

### 事件2：Anthropic发布Teaching Claude Why研究
...

## 二、赛道趋势预测

### 2.1 技术演进趋势
- 多模态融合加速：语音、视觉、文本深度整合
- 推理能力突破：从简单对话到复杂推理
...

### 2.2 商业与产品趋势
- 语音交互成为主流入口
- 垂直领域应用爆发
...

### 2.3 政策与监管风向
- AI安全监管趋严
- 数据隐私保护加强
...

## 三、决策与行动指南

### 3.1 给技术研发与架构师的建议
1. 关注多模态模型架构，储备相关技术能力
2. 优化推理性能，降低延迟和成本
3. 加强AI安全和可解释性研究
...

### 3.2 给产品与业务负责人的建议
1. 布局语音交互场景，抢占用户入口
2. 探索垂直领域应用，寻找PMF
3. 关注成本优化，提升商业可行性
...
```

## 🎓 面试展示要点

向面试官展示时，强调以下几点：

### 1. 系统设计能力
- 完整的数据处理流程（获取→清洗→分析→输出）
- 模块化设计，职责清晰
- 可扩展架构，易于维护

### 2. Prompt工程能力
- 不是简单调用API，而是精心设计分析框架
- 明确定义评分标准（四维度加权）
- 严格约束输出格式（Markdown结构化）
- 硬性要求信源溯源（source、date、url）

### 3. 处理逻辑体现
- **本地预处理**：数据清洗、去重、质量筛选
- **评分体系**：技术创新度×0.35 + 商业影响力×0.35 + 时效性×0.15 + 权威性×0.15
- **优中选优**：筛选Top 3-5核心事件
- **结构化输出**：三大模块（核心事件、趋势预测、决策建议）

### 4. 工程实践
- 完善的错误处理
- 清晰的代码注释
- 详细的文档说明
- 可复现的执行流程

## 📁 项目文件清单

```
AI-try/
├── data/
│   ├── news.txt                   # ✅ 输入：URL列表
│   ├── structured_news.json       # ✅ 中间：抓取的原始数据
│   └── cleaned_news.json          # ✅ 中间：清洗后的数据（12条）
├── output/
│   ├── final_prompt_to_claude.txt # ✅ 生成的Prompt（393行）
│   └── analysis_report.md         # ⏳ 待生成：最终分析报告
├── scripts/
│   ├── extract_ai_news.py         # ✅ 数据抓取脚本
│   ├── prompt_generator.py        # ✅ Prompt生成脚本
│   ├── EXTRACT_README.md          # ✅ 抓取脚本说明
│   └── PROMPT_GENERATOR_README.md # ✅ Prompt生成器说明
├── README.md                      # ✅ 项目总览
├── QUICKSTART.md                  # ✅ 本文件
└── requirements.txt               # ✅ 依赖清单
```

## ⚡ 一键执行（如果需要重新生成）

```bash
# 1. 抓取数据（如果news.txt有更新）
python scripts/extract_ai_news.py

# 2. 手动清洗数据
# 检查 data/structured_news.json
# 清洗后保存为 data/cleaned_news.json

# 3. 生成Prompt
python scripts/prompt_generator.py

# 4. 使用Claude分析
# 复制 output/final_prompt_to_claude.txt 到 Claude
# 保存结果为 output/analysis_report.md
```

## 💡 提示

1. **Prompt已经生成好了**，直接使用即可，无需重新运行脚本
2. **推荐使用Claude Opus或Sonnet**，效果最佳
3. **分析时间约1-2分钟**，请耐心等待
4. **保存完整报告**，包括所有章节
5. **检查信源溯源**，确保每个事件都有source、date、url

## 🎉 完成标志

当你获得包含以下内容的Markdown报告时，即为完成：
- ✅ 3-5个核心事件（每个都有信源溯源）
- ✅ 技术演进趋势分析
- ✅ 商业与产品趋势分析
- ✅ 政策与监管风向分析
- ✅ 给技术团队的建议（3-5条）
- ✅ 给业务团队的建议（3-5条）

---

**祝你面试顺利！** 🚀
