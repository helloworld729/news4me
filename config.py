"""
配置文件
"""
import os

# Flask 配置
DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
TESTING = os.getenv('FLASK_TESTING', 'False').lower() == 'true'

# 服务器配置
HOST = os.getenv('FLASK_HOST', '0.0.0.0')
PORT = int(os.getenv('FLASK_PORT', '5000'))

# 爬虫配置
SCRAPER_TIMEOUT = int(os.getenv('SCRAPER_TIMEOUT', '10'))
CACHE_DURATION = int(os.getenv('CACHE_DURATION', '300'))  # 5分钟

# GitHub 配置
GITHUB_TRENDING_URL = 'https://github.com/trending'

# 日志配置
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

