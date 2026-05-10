#!/usr/bin/env python3
"""
智能AI新闻数据提取脚本
支持多种来源：新闻网站、学术论文、GitHub、博客等
"""

import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime
from typing import Dict, Optional, List
from urllib.parse import urlparse
import time
import sys
import io

# 设置Windows控制台编码
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 配置
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
TIMEOUT = 30
INPUT_FILE = 'data/news.txt'
OUTPUT_FILE = 'data/structured_news.json'


def parse_urls_from_file(file_path: str) -> List[str]:
    """从文件中提取所有URL，改进了对中文干扰的过滤"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        # 更加标准且鲁棒的 URL 正则
        # 匹配 http/https 开头，直到遇到空格、中文、引号或特定符号停止
        url_pattern = r'https?://[^\s\u4e00-\u9fa5\s"\'\(\)]+'

        all_urls = []
        for line in lines:
            found = re.findall(url_pattern, line)
            all_urls.extend(found)

        # 进一步清洗：去除末尾的标点符号（如 ：，。等）
        clean_urls = []
        for url in all_urls:
            # 去除末尾可能误爬的中文冒号或标点
            url = re.sub(r'[:，。、！￥]$', '', url)
            clean_urls.append(url)

        # 去重并保持顺序
        return list(dict.fromkeys(clean_urls))
    except FileNotFoundError:
        print(f"❌ 错误：找不到文件 {file_path}")
        return []


def identify_source_type(url: str) -> str:
    """识别URL类型"""
    domain = urlparse(url).netloc.lower()

    if 'arxiv.org' in domain:
        return 'arxiv'
    elif 'github.com' in domain:
        return 'github'
    elif 'openai.com' in domain:
        return 'openai_blog'
    elif 'anthropic.com' in domain:
        return 'anthropic'
    elif 'qbitai.com' in domain:
        return 'qbitai'
    elif 'jiqizhixin.com' in domain:
        return 'jiqizhixin'
    elif 'geekpark.net' in domain:
        return 'geekpark'
    elif 'cnbc.com' in domain:
        return 'cnbc'
    elif '36kr.com' in domain:
        return '36kr'
    elif 'producthunt.com' in domain:
        return 'producthunt'
    elif 'deeplearning.ai' in domain:
        return 'deeplearning_ai'
    else:
        return 'generic'


def extract_arxiv(soup: BeautifulSoup, url: str) -> Optional[Dict]:
    """提取arXiv论文信息"""
    try:
        title = soup.find('h1', class_='title')
        if title:
            title = title.get_text().replace('Title:', '').strip()

        abstract = soup.find('blockquote', class_='abstract')
        content = abstract.get_text().replace('Abstract:', '').strip() if abstract else ''

        # 提取日期
        date_elem = soup.find('div', class_='dateline')
        date = ''
        if date_elem:
            date_text = date_elem.get_text()
            date_match = re.search(r'\d{1,2}\s+\w+\s+\d{4}', date_text)
            if date_match:
                date = date_match.group()

        return {
            'title': title,
            'content': content,
            'source': 'arXiv',
            'date': date,
            'type': 'academic_paper'
        }
    except Exception as e:
        print(f"  arXiv提取失败: {e}")
        return None


def extract_github(soup: BeautifulSoup, url: str) -> Optional[Dict]:
    """提取GitHub仓库信息"""
    try:
        # 仓库名称
        title_elem = soup.find('strong', itemprop='name')
        if not title_elem:
            title_elem = soup.find('h1')
        title = title_elem.get_text().strip() if title_elem else ''

        # 描述
        about = soup.find('p', class_='f4')
        if not about:
            about = soup.find('p', itemprop='about')
        content = about.get_text().strip() if about else ''

        # README内容作为补充
        if not content:
            readme = soup.find('article', class_='markdown-body')
            if readme:
                paragraphs = readme.find_all('p', limit=3)
                content = ' '.join([p.get_text().strip() for p in paragraphs])

        return {
            'title': title,
            'content': content,
            'source': 'GitHub',
            'date': datetime.now().strftime('%Y-%m-%d'),
            'type': 'code_repository'
        }
    except Exception as e:
        print(f"  GitHub提取失败: {e}")
        return None


def extract_chinese_news(soup: BeautifulSoup, url: str, source_name: str) -> Optional[Dict]:
    """
    增强版中文新闻提取系统
    适配：量子位、机器之心、36Kr、极客公园等
    """
    try:
        title = ""
        content = ""
        date = ""

        # 1. 标题提取：优先找特定类名，后找标准 H1，最后找 Meta
        title_selectors = [
            lambda: soup.find('h1', class_=re.compile(r'article-title|title|post-title')),
            lambda: soup.find('h1'),
            lambda: soup.find('div', class_=re.compile(r'^title$|^article_title$')),
            lambda: soup.find('meta', property='og:title')
        ]

        for selector in title_selectors:
            res = selector()
            if res:
                title = res.get('content') if res.name == 'meta' else res.get_text()
                if title: break
        title = title.strip() if title else ""

        # 2. 内容提取：36Kr 等网站常用 article 或特定 class
        # 我们先尝试定位主容器，避免抓到侧边栏的干扰文字
        content_container = soup.find(['article', 'main']) or \
                            soup.find('div', class_=re.compile(r'content|article-body|post_content|main-content'))

        if content_container:
            # 提取所有段落，过滤掉字数太少的（可能是广告或标签）
            paragraphs = [p.get_text().strip() for p in content_container.find_all('p')
                          if len(p.get_text().strip()) > 20]
            if paragraphs:
                content = '\n\n'.join(paragraphs[:8])  # 增加到前8段，保证信息量

        # 3. 如果内容依然为空，尝试从 Meta Description 抓取简介（保底方案）
        if not content or len(content) < 50:
            meta_desc = soup.find('meta', {'name': 'description'}) or \
                        soup.find('meta', {'property': 'og:description'})
            if meta_desc:
                content = meta_desc.get('content', '').strip() + " (注：正文提取受限，此为摘要)"

        # 4. 日期提取：优先找 time 标签
        date_elem = soup.find(['time', 'span'], class_=re.compile(r'time|date|publish'))
        if date_elem:
            date_text = date_elem.get('datetime') or date_elem.get_text()
            # 简单清洗日期格式：2026-05-10
            date_match = re.search(r'\d{4}[-/]\d{1,2}[-/]\d{1,2}', date_text)
            if date_match:
                date = date_match.group().replace('/', '-')

        if not date:
            date = datetime.now().strftime('%Y-%m-%d')

        # 最终校验
        if not title:
            return None

        return {
            'title': title,
            'content': content if content else "内容提取失败，可能由于反爬虫或动态加载",
            'source': source_name,
            'date': date,
            'type': 'news_article'
        }

    except Exception as e:
        print(f"  [Error] 中文新闻解析异常: {e}")
        return None


def extract_generic(soup: BeautifulSoup, url: str) -> Optional[Dict]:
    """通用提取方法"""
    try:
        # 标题
        title = None
        for selector in [('h1', {}), ('title', {}), ('meta', {'property': 'og:title'})]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                if selector[0] == 'meta':
                    title = elem.get('content', '').strip()
                else:
                    title = elem.get_text().strip()
                if title:
                    break

        # 内容
        content = None
        for selector in [('article', {}), ('div', {'class': 'content'}), ('main', {})]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                paragraphs = elem.find_all('p')
                if paragraphs:
                    content = '\n\n'.join([p.get_text().strip() for p in paragraphs[:5]])
                    if len(content) > 50:
                        break

        # 日期
        date = None
        for selector in [('time', {}), ('meta', {'property': 'article:published_time'})]:
            elem = soup.find(selector[0], selector[1])
            if elem:
                date = elem.get('datetime') or elem.get('content') or elem.get_text()
                if date:
                    date = date.strip()[:10]
                    break

        source = urlparse(url).netloc

        return {
            'title': title,
            'content': content or '内容提取失败',
            'source': source,
            'date': date or datetime.now().strftime('%Y-%m-%d'),
            'type': 'generic'
        } if title else None

    except Exception as e:
        print(f"  通用提取失败: {e}")
        return None


def extract_content(url: str, source_type: str) -> Optional[Dict]:
    """根据来源类型提取内容"""
    try:
        print(f"正在抓取: {url}")
        print(f"  类型: {source_type}")

        response = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')

        # 根据类型选择提取方法
        if source_type == 'arxiv':
            result = extract_arxiv(soup, url)
        elif source_type == 'github':
            result = extract_github(soup, url)
        elif source_type in ['qbitai', 'jiqizhixin', 'geekpark', '36kr']:
            source_names = {
                'qbitai': '量子位',
                'jiqizhixin': '机器之心',
                'geekpark': '极客公园',
                '36kr': '36氪'
            }
            result = extract_chinese_news(soup, url, source_names[source_type])
        elif source_type in ['openai_blog', 'anthropic', 'cnbc', 'deeplearning_ai', 'producthunt']:
            result = extract_generic(soup, url)
        else:
            result = extract_generic(soup, url)

        if result:
            result['url'] = url
            print(f"  ✅ 成功: {result['title'][:50]}...")
            return result
        else:
            print(f"  ⚠️  提取失败")
            return None

    except requests.exceptions.RequestException as e:
        print(f"  ❌ 网络错误: {str(e)}")
        return None
    except Exception as e:
        print(f"  ❌ 解析错误: {str(e)}")
        return None


def main():
    """主函数"""
    print("="*70)
    print("AI新闻智能提取脚本")
    print("="*70)

    # 解析URL
    print(f"\n📖 读取URL列表: {INPUT_FILE}")
    urls = parse_urls_from_file(INPUT_FILE)
    print(f"✅ 找到 {len(urls)} 个URL\n")

    results = []
    success_count = 0

    # 处理每个URL
    for idx, url in enumerate(urls, 1):
        print(f"\n[{idx}/{len(urls)}]")

        # 识别来源类型
        source_type = identify_source_type(url)

        # 提取内容
        result = extract_content(url, source_type)

        if result:
            results.append(result)
            success_count += 1

        # 礼貌延迟
        if idx < len(urls):
            time.sleep(2)

    # 保存结果
    print(f"\n{'='*70}")
    print(f"提取完成！")
    print(f"成功: {success_count}/{len(urls)}")
    print(f"{'='*70}")

    if results:
        with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)

        print(f"\n✅ 数据已保存: {OUTPUT_FILE}")
        print(f"📊 总计: {len(results)} 条记录")

        # 统计
        types = {}
        for r in results:
            t = r.get('type', 'unknown')
            types[t] = types.get(t, 0) + 1

        print(f"\n📈 数据类型分布:")
        for t, count in types.items():
            print(f"  - {t}: {count}")

        # 显示示例
        print(f"\n📄 示例数据:")
        example = results[0]
        print(f"  标题: {example['title']}")
        print(f"  来源: {example['source']}")
        print(f"  日期: {example['date']}")
        print(f"  内容长度: {len(example['content'])} 字符")
    else:
        print("\n⚠️  没有成功提取任何数据")


if __name__ == '__main__':
    main()