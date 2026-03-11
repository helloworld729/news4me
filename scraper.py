"""
GitHub Trending 爬虫模块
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


class GitHubTrendingScraper:
    """爬取 GitHub Trending 榜单"""

    BASE_URL = "https://github.com/trending"

    def __init__(self, since: str = "daily"):
        """
        初始化爬虫

        Args:
            since: 时间范围，可选 'daily', 'weekly', 'monthly'
        """
        self.since = since
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })

    def scrape(self) -> List[Dict]:
        """
        爬取 GitHub Trending 榜单

        Returns:
            包含仓库信息的列表
        """
        try:
            url = f"{self.BASE_URL}?since={self.since}"
            logger.info(f"开始爬取: {url}")

            response = self.session.get(url, timeout=10)
            response.raise_for_status()

            soup = BeautifulSoup(response.content, 'html.parser')
            repositories = self._parse_repositories(soup)

            logger.info(f"成功爬取 {len(repositories)} 个仓库")
            return repositories

        except requests.RequestException as e:
            logger.error(f"爬取失败: {e}")
            return []

    def _parse_repositories(self, soup: BeautifulSoup) -> List[Dict]:
        """
        解析仓库信息

        Args:
            soup: BeautifulSoup 对象

        Returns:
            仓库信息列表
        """
        repositories = []

        # 查找所有仓库项
        for article in soup.find_all('article', class_='Box-row'):
            try:
                repo_info = self._extract_repo_info(article)
                if repo_info:
                    repositories.append(repo_info)
            except Exception as e:
                logger.warning(f"解析单个仓库失败: {e}")
                continue

        return repositories

    def _extract_repo_info(self, article) -> Dict:
        """
        提取单个仓库的信息

        Args:
            article: 仓库项的 HTML 元素

        Returns:
            仓库信息字典
        """
        try:
            # 获取仓库名称和链接
            repo_link = article.find('h2', class_='h3').find('a')
            if not repo_link:
                return None

            repo_url = repo_link.get('href', '').strip('/')
            repo_name = repo_url.split('/')[-1]
            repo_owner = repo_url.split('/')[-2]

            # 获取描述
            description_elem = article.find('p', class_='col-9')
            description = description_elem.get_text(strip=True) if description_elem else ""

            # 获取语言
            language = ""
            lang_elem = article.find('span', {'itemprop': 'programmingLanguage'})
            if lang_elem:
                language = lang_elem.get_text(strip=True)

            # 获取星标数
            stars_today = ""
            stars_elem = article.find('span', class_='d-inline-block float-sm-right')
            if stars_elem:
                stars_today = stars_elem.get_text(strip=True)

            # 获取总星标数
            stars_link = article.find('a', href=lambda x: x and 'stargazers' in x)
            total_stars = ""
            if stars_link:
                total_stars = stars_link.get_text(strip=True)

            return {
                'name': repo_name,
                'owner': repo_owner,
                'url': f'https://github.com/{repo_url}',
                'description': description,
                'language': language,
                'stars_today': stars_today,
                'total_stars': total_stars,
            }

        except Exception as e:
            logger.error(f"提取仓库信息失败: {e}")
            return None


def get_trending_repositories(since: str = "daily") -> List[Dict]:
    """
    获取 GitHub Trending 仓库列表

    Args:
        since: 时间范围

    Returns:
        仓库信息列表
    """
    scraper = GitHubTrendingScraper(since=since)
    return scraper.scrape()


def save_to_json(repositories: List[Dict], filename: str = None) -> str:
    """
    保存仓库数据到 JSON 文件

    Args:
        repositories: 仓库列表
        filename: 文件名，不指定则使用默认名称

    Returns:
        保存文件的完整路径
    """
    # 创建数据目录
    data_dir = "data/github_trend"
    os.makedirs(data_dir, exist_ok=True)

    # 生成文件名
    if filename is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"trending_{timestamp}.json"

    file_path = os.path.join(data_dir, filename)

    # 构建完整的数据结构
    data = {
        "metadata": {
            "title": "GitHub Trending",
            "source": "https://github.com/trending?since=daily",
            "timestamp": datetime.now().isoformat(),
            "total_count": len(repositories)
        },
        "repositories": repositories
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
    repositories = get_trending_repositories(since="daily")

    if repositories:
        print(f"\n✅ 成功爬取 {len(repositories)} 个仓库\n")

        # 打印前5个仓库信息
        print("=" * 60)
        print("📊 仓库预览 (前5个)")
        print("=" * 60)
        for i, repo in enumerate(repositories[:5], 1):
            print(f"\n{i}. {repo['owner']}/{repo['name']}")
            print(f"   描述: {repo['description'][:60]}")
            print(f"   语言: {repo['language']}")
            print(f"   总星标: {repo['total_stars']}")
            print(f"   今日星标: {repo['stars_today']}")

        # 保存数据
        print(f"\n{'='*60}")
        print("💾 保存数据...")
        print("=" * 60)
        file_path = save_to_json(repositories, filename="trending.json")

        if file_path:
            print(f"\n✅ 数据已保存到: {file_path}")

            # 显示文件信息
            file_size = os.path.getsize(file_path) / 1024  # KB
            print(f"📦 文件大小: {file_size:.2f} KB")
        else:
            print("\n❌ 保存失败")
    else:
        print("❌ 爬取失败")

