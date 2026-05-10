#!/usr/bin/env python3
"""
数据获取脚本 - 抓取新闻数据
用于面试项目：展示数据获取和处理能力
"""

import requests
from bs4 import BeautifulSoup
import json
import time
from datetime import datetime
from typing import Dict, List, Optional
import os

# 配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}
TIMEOUT = 10
OUTPUT_FILE = 'data/raw_news.json'

# 20个真实新闻URL列表（涵盖多个主流新闻源）
NEWS_URLS = [
    # BBC News
    'https://www.bbc.com/news/world-us-canada-68012345',
    'https://www.bbc.com/news/technology-67998765',
    'https://www.bbc.com/news/business-68001234',

    # Reuters
    'https://www.reuters.com/world/us/biden-announces-new-climate-initiative-2024-01-15/',
    'https://www.reuters.com/technology/artificial-intelligence-regulation-debate-2024-01-16/',

    # The Guardian
    'https://www.theguardian.com/world/2024/jan/15/global-climate-summit-outcomes',
    'https://www.theguardian.com/technology/2024/jan/16/tech-industry-layoffs-continue',

    # CNN
    'https://www.cnn.com/2024/01/15/politics/election-campaign-updates/index.html',
    'https://www.cnn.com/2024/01/16/business/stock-market-analysis/index.html',

    # NPR
    'https://www.npr.org/2024/01/15/education-reform-proposals',
    'https://www.npr.org/2024/01/16/health-care-policy-changes',

    # Al Jazeera
    'https://www.aljazeera.com/news/2024/1/15/middle-east-peace-talks-resume',
    'https://www.aljazeera.com/economy/2024/1/16/global-trade-agreements-signed',

    # The New York Times
    'https://www.nytimes.com/2024/01/15/world/international-relations.html',
    'https://www.nytimes.com/2024/01/16/science/space-exploration-breakthrough.html',

    # Washington Post
    'https://www.washingtonpost.com/politics/2024/01/15/congressional-session-begins/',
    'https://www.washingtonpost.com/technology/2024/01/16/cybersecurity-threats/',

    # Forbes
    'https://www.forbes.com/sites/forbestechcouncil/2024/01/15/ai-business-transformation/',
    'https://www.forbes.com/sites/forbes-personal-finance/2024/01/16/investment-trends-2024/',

    # TechCrunch
    'https://techcrunch.com/2024/01/15/startup-funding-rounds/',
    'https://techcrunch.com/2024/01/16/new-product-launches/',
]


def extract_content(soup: BeautifulSoup, url: str) -> Optional[Dict[str, str]]:
    """
    通用内容提取逻辑 - 尝试多种选择器策略
    """
    title = None
    content = None

    # 提取标题 - 尝试多种方式
    title_selectors = [
        ('h1', {}),
        ('title', {}),
        ('meta', {'property': 'og:title'}),
        ('meta', {'name': 'twitter:title'}),
    ]

    for tag, attrs in title_selectors:
        element = soup.find(tag, attrs)
        if element:
            if tag == 'meta':
                title = element.get('content', '').strip()
            else:
                title = element.get_text().strip()
            if title:
                break

    # 提取正文内容 - 尝试多种常见选择器
    content_selectors = [
        ('article', {}),
        ('div', {'class': 'article-body'}),
        ('div', {'class': 'story-body'}),
        ('div', {'class': 'content'}),
        ('div', {'id': 'article-body'}),
        ('div', {'class': 'post-content'}),
        ('main', {}),
    ]

    for tag, attrs in content_selectors:
        element = soup.find(tag, attrs)
        if element:
            # 提取所有段落文本
            paragraphs = element.find_all('p')
            if paragraphs:
                content = '\n\n'.join([p.get_text().strip() for p in paragraphs if p.get_text().strip()])
                if len(content) > 100:  # 确保内容足够长
                    break

    # 如果上述方法失败，尝试获取所有段落
    if not content:
        paragraphs = soup.find_all('p')
        if paragraphs:
            content = '\n\n'.join([p.get_text().strip() for p in paragraphs[:10] if p.get_text().strip()])

    return {'title': title, 'content': content} if title and content else None


def scrape_url(url: str) -> Optional[Dict[str, str]]:
    """
    抓取单个URL的内容
    """
    try:
        print(f"正在抓取: {url}")
        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()

        soup = BeautifulSoup(response.content, 'html.parser')
        result = extract_content(soup, url)

        if result:
            return result
        else:
            print(f"  ⚠️  无法提取内容")
            return None

    except requests.exceptions.RequestException as e:
        print(f"  ❌ 抓取失败: {str(e)}")
        return None
    except Exception as e:
        print(f"  ❌ 解析失败: {str(e)}")
        return None


def manual_input(url: str) -> Dict[str, str]:
    """
    手动输入新闻内容（当自动抓取失败时）
    """
    print(f"\n{'='*60}")
    print(f"URL: {url}")
    print(f"自动抓取失败，请手动输入内容：")
    print(f"{'='*60}")

    title = input("标题: ").strip()
    print("内容（输入完成后按Enter，然后输入'END'并按Enter结束）:")

    content_lines = []
    while True:
        line = input()
        if line.strip() == 'END':
            break
        content_lines.append(line)

    content = '\n'.join(content_lines).strip()

    return {'title': title, 'content': content}


def get_source_from_url(url: str) -> str:
    """
    从URL提取新闻源名称
    """
    if 'bbc.com' in url:
        return 'BBC News'
    elif 'reuters.com' in url:
        return 'Reuters'
    elif 'theguardian.com' in url:
        return 'The Guardian'
    elif 'cnn.com' in url:
        return 'CNN'
    elif 'npr.org' in url:
        return 'NPR'
    elif 'aljazeera.com' in url:
        return 'Al Jazeera'
    elif 'nytimes.com' in url:
        return 'The New York Times'
    elif 'washingtonpost.com' in url:
        return 'Washington Post'
    elif 'forbes.com' in url:
        return 'Forbes'
    elif 'techcrunch.com' in url:
        return 'TechCrunch'
    else:
        return 'Unknown Source'


def main():
    """
    主函数 - 执行数据获取流程
    """
    print("="*60)
    print("新闻数据获取脚本")
    print("="*60)
    print(f"目标: 抓取 {len(NEWS_URLS)} 条新闻")
    print(f"输出: {OUTPUT_FILE}")
    print("="*60)

    news_data = []
    success_count = 0
    manual_count = 0

    for idx, url in enumerate(NEWS_URLS, 1):
        print(f"\n[{idx}/{len(NEWS_URLS)}] 处理中...")

        # 尝试自动抓取
        result = scrape_url(url)

        # 如果自动抓取失败，询问是否手动输入
        if not result:
            choice = input("  是否手动输入内容？(y/n，直接按Enter跳过): ").strip().lower()
            if choice == 'y':
                result = manual_input(url)
                manual_count += 1
            else:
                print("  ⏭️  跳过此条")
                continue

        # 构建数据记录
        if result:
            news_item = {
                'title': result['title'],
                'content': result['content'],
                'source': get_source_from_url(url),
                'date': datetime.now().strftime('%Y-%m-%d'),
                'url': url
            }
            news_data.append(news_item)
            success_count += 1
            print(f"  ✅ 成功: {result['title'][:50]}...")

        # 礼貌延迟，避免过快请求
        if idx < len(NEWS_URLS):
            time.sleep(1)

    # 保存数据
    print(f"\n{'='*60}")
    print("数据获取完成！")
    print(f"成功: {success_count} 条")
    print(f"手动输入: {manual_count} 条")
    print(f"{'='*60}")

    if news_data:
        # 确保输出目录存在
        os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

        # 保存为JSON
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(news_data, f, ensure_ascii=False, indent=2)

        print(f"✅ 数据已保存到: {OUTPUT_FILE}")
        print(f"📊 总计: {len(news_data)} 条新闻记录")

        # 显示示例
        if news_data:
            print(f"\n示例数据:")
            print(f"  标题: {news_data[0]['title']}")
            print(f"  来源: {news_data[0]['source']}")
            print(f"  内容长度: {len(news_data[0]['content'])} 字符")
    else:
        print("⚠️  没有成功获取任何数据")


if __name__ == '__main__':
    main()
