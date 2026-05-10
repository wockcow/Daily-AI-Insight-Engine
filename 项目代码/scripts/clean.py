import json
import re
from datetime import datetime

def clean_data(input_file, output_file):
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)

    cleaned_results = []
    seen_titles = set()

    for entry in data:
        # 1. 过滤掉提取失败或内容过短的记录
        content = entry.get('content', '')
        if "内容提取失败" in content or len(content) < 30:
            continue
            
        # 2. 去重处理（基于标题）
        title = entry.get('title', '').strip()
        if title in seen_titles:
            continue
        seen_titles.add(title)

        # 3. 清洗正文杂质
        # 去除摘要备注
        content = content.replace("(注：正文提取受限，此为摘要)", "")
        # 去除版权声明（正则匹配）
        content = re.sub(r'版权所有.*?必究。?', '', content)
        # 去除多余的空行和首尾空格
        content = re.sub(r'\n\s*\n', '\n\n', content).strip()

        # 4. 统一日期格式为 YYYY-MM-DD
        raw_date = entry.get('date', '')
        clean_date = raw_date
        try:
            # 处理 "29 Jan 2026" 这种格式
            if re.search(r'[A-Za-z]', raw_date):
                dt = datetime.strptime(raw_date, '%d %b %Y')
                clean_date = dt.strftime('%Y-%m-%d')
            # 确保已经是 YYYY-MM-DD 的也符合标准
            elif re.match(r'\d{4}-\d{2}-\d{2}', raw_date):
                clean_date = raw_date[:10]
        except Exception:
            clean_date = datetime.now().strftime('%Y-%m-%d')

        # 5. 更新条目
        entry['title'] = title
        entry['content'] = content
        entry['date'] = clean_date
        
        cleaned_results.append(entry)

    # 导出结果
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_results, f, ensure_ascii=False, indent=2)

    print(f"清洗完成！")
    print(f"原始数据: {len(data)} 条")
    print(f"清洗后数据: {len(cleaned_results)} 条")

if __name__ == "__main__":
    # 假设你的原始文件名为 structured_news.json
    clean_data('data/structured_news.json', 'data/cleaned_news.json')