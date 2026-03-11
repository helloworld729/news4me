"""
爬虫测试脚本
"""
import logging
import sys

from scraper import get_trending_repositories

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_scraper():
    """测试爬虫功能"""
    logger.info("开始测试爬虫...")

    print("\n" + "="*60)
    print("🧪 GitHub Trending 爬虫测试")
    print("="*60 + "\n")

    try:
        # 测试爬取
        logger.info("爬取 GitHub Trending 榜单...")
        repositories = get_trending_repositories(since="daily")

        if not repositories:
            logger.warning("⚠️ 没有获取到数据")
            print("❌ 测试失败: 未获取到数据")
            return False

        logger.info(f"✓ 成功获取 {len(repositories)} 个仓库")
        print(f"✅ 成功获取 {len(repositories)} 个仓库\n")

        # 显示前5个仓库的信息
        print("📊 仓库信息预览 (前5个):\n")
        for i, repo in enumerate(repositories[:5], 1):
            print(f"{i}. {repo['owner']}/{repo['name']}")
            print(f"   📝 描述: {repo['description'][:60]}..." if len(repo['description']) > 60 else f"   📝 描述: {repo['description']}")
            print(f"   💻 语言: {repo['language']}")
            print(f"   ⭐ 总星标: {repo['total_stars']}")
            print(f"   📈 今日星标: {repo['stars_today']}")
            print()

        # 数据验证
        print("🔍 数据验证:")
        sample_repo = repositories[0]

        checks = [
            ("仓库名称", bool(sample_repo.get('name'))),
            ("仓库所有者", bool(sample_repo.get('owner'))),
            ("仓库URL", bool(sample_repo.get('url'))),
            ("描述", bool(sample_repo.get('description'))),
        ]

        all_passed = True
        for check_name, passed in checks:
            status = "✅" if passed else "❌"
            print(f"  {status} {check_name}")
            if not passed:
                all_passed = False

        print("\n" + "="*60)
        if all_passed:
            print("✅ 所有测试通过!")
            print("="*60 + "\n")
            return True
        else:
            print("❌ 部分测试失败!")
            print("="*60 + "\n")
            return False

    except Exception as e:
        logger.error(f"❌ 测试异常: {e}", exc_info=True)
        print(f"❌ 测试失败: {e}")
        return False


if __name__ == "__main__":
    success = test_scraper()
    sys.exit(0 if success else 1)

