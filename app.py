"""
News4Me - 个性化新闻聚合应用
阶段1-3: GitHub Trending、公众号热榜、量子位资讯展示
"""
import json
import logging
import os

from flask import Flask, render_template, jsonify, request

app = Flask(__name__, template_folder='templates')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# 数据文件路径
GITHUB_JSON_PATH = "data/github_trend/trending.json"
GZH_JSON_PATH = "data/github_gzh/gzh.json"
QBITAI_JSON_PATH = "data/量子位/qbitai.json"


def load_json_file(file_path):
    """从 JSON 文件加载数据"""
    try:
        if os.path.exists(file_path):
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"成功加载: {file_path}")
            return data
        else:
            logger.warning(f"文件不存在: {file_path}")
            return None
    except Exception as e:
        logger.error(f"加载文件失败 {file_path}: {e}")
        return None


def transform_github_data(data):
    """将 GitHub 数据转换为统一格式"""
    if not data:
        return []

    repositories = data.get('repositories', [])
    result = []

    for i, repo in enumerate(repositories):
        # 简化处理，直接使用字符串格式
        stars_today = repo.get('stars_today', '')
        total_stars = repo.get('total_stars', '')

        # 尝试提取数字用于排序
        try:
            hot_value = int(stars_today.replace(' stars today', '').replace(',', '')) if stars_today else 0
        except:
            hot_value = 0

        result.append({
            'id': repo.get('url', ''),
            'type': 'github',
            'rank': i + 1,
            'title': f"{repo.get('owner', '')}/{repo.get('name', '')}",
            'subtitle': repo.get('language', 'Unknown'),
            'description': repo.get('description', ''),
            'author': repo.get('owner', ''),
            'read_count': 0,
            'hot_value': hot_value,
            'url': repo.get('url', ''),
            'meta': {
                'language': repo.get('language', ''),
                'total_stars': total_stars,
                'stars_today': stars_today
            }
        })

    return result


def transform_gzh_data(data):
    """将公众号数据转换为统一格式"""
    if not data:
        return []

    articles = data.get('articles', [])
    result = []

    for i, article in enumerate(articles):
        # 检查 URL 是否为示例 URL，如果是则置空
        url = article.get('url', '')
        if 'sample' in url or 'example' in url:
            url = ''

        result.append({
            'id': article.get('content_id', ''),
            'type': 'gzh',
            'rank': article.get('rank', i + 1),
            'title': article.get('title', ''),
            'subtitle': article.get('wechat_name', ''),
            'description': '',
            'author': article.get('wechat_account', ''),
            'read_count': article.get('read_count', 0),
            'hot_value': article.get('hot_value', 0),
            'url': url,
            'image': article.get('image', ''),
            'meta': {
                'like_count': article.get('like_count', 0),
                'comment_count': article.get('comment_count', 0),
                'forward_count': article.get('forward_count', 0)
            }
        })

    return result


def transform_qbitai_data(data):
    """将量子位数据转换为统一格式"""
    if not data:
        return []

    articles = data.get('articles', [])
    result = []

    for i, article in enumerate(articles):
        result.append({
            'id': article.get('url', ''),
            'type': 'qbitai',
            'rank': article.get('rank', i + 1),
            'title': article.get('title', ''),
            'subtitle': '量子位 - AI科技资讯',
            'description': article.get('description', ''),
            'author': article.get('author', '量子位'),
            'read_count': 0,
            'hot_value': 1000 - i,  # 按排名设置热度
            'url': article.get('url', ''),
            'image': article.get('image', ''),
            'meta': {
                'source': article.get('source', '量子位'),
                'category': article.get('category', 'AI科技资讯'),
                'publish_time': article.get('publish_time', '')
            }
        })

    return result


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/api/news')
def api_news():
    """API: 获取所有新闻 (GitHub + 公众号 + 量子位)"""
    try:
        news_type = request.args.get('type', 'all')  # all, github, gzh, qbitai

        all_news = []

        # 加载 GitHub 数据
        if news_type in ['all', 'github']:
            github_data = load_json_file(GITHUB_JSON_PATH)
            if github_data:
                github_news = transform_github_data(github_data)
                all_news.extend(github_news)

        # 加载公众号数据
        if news_type in ['all', 'gzh']:
            gzh_data = load_json_file(GZH_JSON_PATH)
            if gzh_data:
                gzh_news = transform_gzh_data(gzh_data)
                all_news.extend(gzh_news)

        # 加载量子位数据
        if news_type in ['all', 'qbitai']:
            qbitai_data = load_json_file(QBITAI_JSON_PATH)
            if qbitai_data:
                qbitai_news = transform_qbitai_data(qbitai_data)
                all_news.extend(qbitai_news)

        # 按热度排序
        all_news.sort(key=lambda x: x['hot_value'], reverse=True)

        return jsonify({
            'success': True,
            'data': all_news,
            'count': len(all_news),
            'type': news_type
        })
    except Exception as e:
        logger.error(f"API 错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/trending')
def api_trending():
    """API: GitHub Trending (向后兼容)"""
    try:
        data = load_json_file(GITHUB_JSON_PATH)

        if data is None:
            return jsonify({
                'success': False,
                'error': 'GitHub 数据不存在'
            }), 404

        return jsonify({
            'success': True,
            'data': data.get('repositories', []),
            'metadata': data.get('metadata', {}),
            'count': len(data.get('repositories', []))
        })
    except Exception as e:
        logger.error(f"API 错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/gzh')
def api_gzh():
    """API: 公众号热榜"""
    try:
        data = load_json_file(GZH_JSON_PATH)

        if data is None:
            return jsonify({
                'success': False,
                'error': '公众号数据不存在'
            }), 404

        return jsonify({
            'success': True,
            'data': data.get('articles', []),
            'metadata': data.get('metadata', {}),
            'count': len(data.get('articles', []))
        })
    except Exception as e:
        logger.error(f"API 错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/qbitai')
def api_qbitai():
    """API: 量子位资讯"""
    try:
        data = load_json_file(QBITAI_JSON_PATH)

        if data is None:
            return jsonify({
                'success': False,
                'error': '量子位数据不存在'
            }), 404

        return jsonify({
            'success': True,
            'data': data.get('articles', []),
            'metadata': data.get('metadata', {}),
            'count': len(data.get('articles', []))
        })
    except Exception as e:
        logger.error(f"API 错误: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    logger.info("启动 News4Me 应用...")
    app.run(debug=True, host='0.0.0.0', port=port)

