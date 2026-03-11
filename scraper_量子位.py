"""
量子位新闻爬虫模块
从 https://www.qbitai.com/ 爬取AI科技资讯
"""
import json
import logging
import os
from datetime import datetime
from typing import List, Dict

import requests
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QbitaiScraper:
    """量子位新闻爬虫"""

    BASE_URL = "https://www.qbitai.com"
    CATEGORY_URL = "https://www.qbitai.com/"  # 直接用首页

    def __init__(self):
        """初始化爬虫"""
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Cache-Control': 'max-age=0',
            'Upgrade-Insecure-Requests': '1',
        })

    def scrape(self, min_articles: int = 15) -> List[Dict]:
        """
        爬取量子位资讯，支持多页爬取

        Args:
            min_articles: 最少爬取的文章数

        Returns:
            包含文章信息的列表
        """
        all_articles = []
        seen_urls = set()

        try:
            logger.info(f"开始爬取量子位资讯（目标: {min_articles}篇）")

            # 爬取多个页面直到达到目标数量
            for page in range(1, 5):  # 最多爬取4页
                if page == 1:
                    url = self.CATEGORY_URL
                else:
                    url = f"{self.BASE_URL}/page/{page}/"

                logger.info(f"正在爬取第 {page} 页: {url}")

                response = self.session.get(url, timeout=15)
                response.encoding = 'utf-8'

                if response.status_code != 200:
                    logger.warning(f"第{page}页请求失败: {response.status_code}")
                    break

                soup = BeautifulSoup(response.text, 'html.parser')
                articles = self._parse_articles(soup, seen_urls)

                if not articles:
                    logger.info(f"第{page}页没有新文章，停止爬取")
                    break

                all_articles.extend(articles)
                logger.info(f"第{page}页获取 {len(articles)} 篇新文章，累计 {len(all_articles)} 篇")

                # 达到目标数量就停止
                if len(all_articles) >= min_articles:
                    logger.info(f"已达到目标数量 {min_articles}，停止爬取")
                    break

            logger.info(f"成功爬取 {len(all_articles)} 篇文章")
            return all_articles

        except Exception as e:
            logger.error(f"爬取失败: {e}")
            return all_articles

    def _parse_articles(self, soup: BeautifulSoup, seen_urls: set) -> List[Dict]:
        """解析文章列表"""
        articles = []

        try:
            # 查找所有包含文章链接的a标签（URL包含/202表示年份）
            all_links = soup.find_all('a', href=True)
            article_links = [a for a in all_links if '/202' in a.get('href', '')]

            logger.info(f"找到 {len(article_links)} 个文章链接")

            for link in article_links:
                url = link['href']

                # 去重
                if url in seen_urls:
                    continue
                seen_urls.add(url)

                # 获取标题
                title = link.get_text(strip=True)
                if not title or len(title) < 5:
                    continue

                # 构建完整URL
                if not url.startswith('http'):
                    url = self.BASE_URL + url

                # 尝试获取更多信息（从父容器）
                container = link.find_parent(['article', 'div', 'li'])

                # 提取描述
                description = ''
                if container:
                    desc_elem = container.find('p')
                    if desc_elem and desc_elem != link:
                        desc_text = desc_elem.get_text(strip=True)
                        if desc_text and desc_text != title:
                            description = desc_text[:200]

                # 提取图片
                image_url = ''
                if container:
                    img_elem = container.find('img')
                    if img_elem:
                        image_url = img_elem.get('src') or img_elem.get('data-src') or ''
                        if image_url and not image_url.startswith('http'):
                            image_url = self.BASE_URL + image_url

                articles.append({
                    'rank': len(articles) + 1,
                    'title': title,
                    'url': url,
                    'description': description,
                    'author': '量子位',
                    'publish_time': datetime.now().strftime('%Y-%m-%d'),
                    'image': image_url,
                    'source': '量子位',
                    'category': 'AI科技资讯',
                })

                # 达到目标数量就停止
                if len(articles) >= 20:
                    break

        except Exception as e:
            logger.error(f"解析文章列表失败: {e}")

        return articles


def scrape_qbitai() -> List[Dict]:
    """
    爬取量子位资讯

    Returns:
        文章信息列表
    """
    scraper = QbitaiScraper()
    return scraper.scrape()


def save_to_json(articles: List[Dict], filename: str = None) -> str:
    """
    保存文章数据到 JSON 文件

    Args:
        articles: 文章列表
        filename: 文件名，不指定则使用默认名称

    Returns:
        保存文件的完整路径
    """
    # 创建数据目录
    data_dir = "data/量子位"
    os.makedirs(data_dir, exist_ok=True)

    # 生成文件名
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"qbitai_{timestamp}.json"

    file_path = os.path.join(data_dir, filename)

    # 构建完整的数据结构
    data = {
        "metadata": {
            "title": "量子位 - AI科技资讯",
            "source": "https://www.qbitai.com/",
            "platform": "量子位",
            "timestamp": datetime.now().isoformat(),
            "total_count": len(articles)
        },
        "articles": articles
    }

    # 保存为 JSON
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        logger.info(f"数据已保存到: {file_path}")
        return file_path
    except Exception as e:
        logger.error(f"保存数据失败: {e}")
        return None


if __name__ == "__main__":
    print("\n🚀 开始爬取量子位资讯...")
    print("=" * 70)

    articles = scrape_qbitai()

    if articles:
        print(f"\n✅ 成功爬取 {len(articles)} 篇文章\n")

        # 统计有链接的文章数
        with_url = sum(1 for a in articles if a.get('url'))
        print(f"📊 数据统计:")
        print(f"   总文章数: {len(articles)}")
        print(f"   有效链接: {with_url}")
        print(f"   无链接: {len(articles) - with_url}")

        # 打印前5篇文章信息
        print(f"\n{'='*70}")
        print("📰 文章预览 (前5篇)")
        print("=" * 70)
        for i, article in enumerate(articles[:5], 1):
            print(f"\n{i}. {article['title'][:65]}")
            if len(article['title']) > 65:
                print(f"   {article['title'][65:]}")
            print(f"   👤 作者: {article['author']}")
            print(f"   📅 时间: {article['publish_time']}")
            if article.get('description'):
                desc = article['description'][:80]
                print(f"   📝 摘要: {desc}{'...' if len(article['description']) > 80 else ''}")
            url_status = "✅ 有链接" if article['url'] else "❌ 暂无链接"
            print(f"   🔗 链接: {url_status}")
            if article['url']:
                print(f"      {article['url'][:70]}")

        # 保存数据
        print(f"\n{'='*70}")
        print("💾 保存数据...")
        print("=" * 70)
        file_path = save_to_json(articles, filename="qbitai.json")

        if file_path:
            print(f"\n✅ 数据已保存到: {file_path}")

            # 显示文件信息
            file_size = os.path.getsize(file_path) / 1024  # KB
            print(f"📦 文件大小: {file_size:.2f} KB")
            print(f"\n{'='*70}")
            print("✨ 爬取完成！")
            print("=" * 70)
        else:
            print("\n❌ 保存失败")
    else:
        print("\n❌ 爬取失败，未获取到文章")
