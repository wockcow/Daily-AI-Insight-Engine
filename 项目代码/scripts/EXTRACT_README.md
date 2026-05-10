# AI新闻智能提取脚本使用说明

## 功能概述

`extract_ai_news.py` 是一个智能的AI新闻数据提取脚本，能够：
- 自动识别多种来源类型（学术论文、GitHub、新闻网站等）
- 提取结构化数据：标题、正文内容、来源、发布时间
- 支持中英文新闻网站
- 保存为JSON格式

## 支持的数据源

### 学术论文
- ✅ arXiv（提取标题、摘要、发布日期）

### 代码仓库
- ✅ GitHub（提取仓库名、描述、README）

### 中文媒体
- ✅ 量子位 (qbitai.com)
- ✅ 机器之心 (jiqizhixin.com)
- ✅ 极客公园 (geekpark.net)
- ✅ 36氪 (36kr.com)

### 英文媒体
- ✅ OpenAI Blog
- ✅ Anthropic News
- ✅ CNBC
- ✅ DeepLearning.AI
- ✅ Product Hunt

### 通用网站
- ✅ 其他任何网站（使用通用提取策略）

## 使用方法

### 1. 准备URL列表
将所有URL放入 `data/news.txt` 文件中（任意格式，脚本会自动提取）

### 2. 运行脚本
```bash
python scripts/extract_ai_news.py
```

### 3. 查看结果
结果保存在 `data/structured_news.json`

## 输出格式

```json
[
  {
    "title": "文章标题",
    "content": "正文内容或摘要",
    "source": "来源名称",
    "date": "2026-05-11",
    "url": "原始URL",
    "type": "数据类型"
  }
]
```

### 数据类型说明
- `academic_paper`: 学术论文
- `code_repository`: 代码仓库
- `news_article`: 新闻文章
- `generic`: 通用网页

## 特性

✅ **智能识别**: 自动识别URL类型并使用对应提取策略  
✅ **多源支持**: 支持学术、代码、新闻等多种来源  
✅ **中英文**: 同时支持中英文网站  
✅ **容错处理**: 网络错误、解析失败自动跳过  
✅ **进度显示**: 实时显示提取进度和状态  

## 示例

### 输入 (data/news.txt)
```
openai blog：https://openai.com/index/advancing-voice-intelligence/
arxiv：https://arxiv.org/abs/2601.21464
github：https://github.com/affaan-m/everything-claude-code
量子位：https://www.qbitai.com/2026/05/415048.html
```

### 输出 (data/structured_news.json)
```json
[
  {
    "title": "Advancing Voice Intelligence with New Models",
    "content": "Today we're introducing...",
    "source": "openai.com",
    "date": "2026-05-11",
    "url": "https://openai.com/index/advancing-voice-intelligence/",
    "type": "generic"
  },
  ...
]
```

## 注意事项

1. **网络访问**: 需要能够访问目标网站
2. **反爬限制**: 某些网站可能有反爬机制，脚本会自动跳过
3. **延迟设置**: 脚本在请求间有2秒延迟，避免被封禁
4. **内容长度**: 正文内容默认提取前5段，避免过长

## 故障排除

### 提取失败
- 检查网络连接
- 某些网站可能需要登录或有地区限制
- 可以尝试手动访问URL确认是否可访问

### 内容不完整
- 不同网站的HTML结构不同，脚本使用多种选择器尝试
- 可以根据具体网站调整提取逻辑

## 扩展

如需支持新的网站类型：
1. 在 `identify_source_type()` 中添加识别规则
2. 创建对应的提取函数（参考 `extract_arxiv()` 等）
3. 在 `extract_content()` 中添加调用逻辑
