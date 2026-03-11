# News4Me - 使用指南

## 📋 项目概述

News4Me 是一个个性化新闻聚合应用。

**阶段1**: 爬取并展示 GitHub Trending 榜单

## 🚀 快速开始

### 1. 环境要求

- Python 3.7+
- pip (Python 包管理器)

### 2. 安装依赖

```bash
# 创建虚拟环境 (可选但推荐)
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# 或
venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt
```

### 3. 运行应用

#### 方法1: 使用启动脚本 (macOS/Linux)

```bash
chmod +x run.sh
./run.sh
```

#### 方法2: 手动启动

```bash
# 激活虚拟环境
source venv/bin/activate  # macOS/Linux

# 运行测试
python3 test_scraper.py

# 启动应用
python3 app.py
```

### 4. 访问应用

打开浏览器访问: **http://localhost:5000**

## 📁 项目结构

```
news4me/
├── app.py                 # Flask 主应用
├── scraper.py             # GitHub Trending 爬虫
├── config.py              # 配置文件
├── test_scraper.py        # 爬虫测试脚本
├── requirements.txt       # Python 依赖
├── run.sh                 # 启动脚本
├── templates/
│   └── index.html         # 前端页面
├── 进度清单               # 项目进度
├── 阶段1任务              # 阶段1任务说明
└── README.md              # 项目说明
```

## 🎯 主要功能

### 1. 爬虫模块 (scraper.py)

- **功能**: 爬取 GitHub Trending 榜单
- **支持时间范围**:
  - `daily` - 每日热榜
  - `weekly` - 每周热榜
  - `monthly` - 每月热榜
- **提取信息**:
  - 仓库名称和所有者
  - 仓库描述
  - 编程语言
  - 总星标数
  - 今日星标数
  - 仓库链接

### 2. Web 应用 (app.py)

Flask 后端应用，提供以下 API 接口:

#### API 端点

| 端点 | 方法 | 描述 |
|-----|------|------|
| `/` | GET | 主页面 |
| `/api/trending` | GET | 获取 Trending 数据 (实时爬取) |
| `/api/trending/cached` | GET | 获取缓存的 Trending 数据 |
| `/api/health` | GET | 健康检查 |

#### 查询参数

- `since`: 时间范围 (daily/weekly/monthly)，默认为 daily

#### 响应示例

```json
{
  "success": true,
  "data": [
    {
      "name": "repo_name",
      "owner": "owner_name",
      "url": "https://github.com/owner/repo",
      "description": "仓库描述",
      "language": "Python",
      "total_stars": "12.3k",
      "stars_today": "520"
    }
  ],
  "count": 25,
  "timestamp": "2024-03-11T10:30:00"
}
```

### 3. 前端界面 (templates/index.html)

现代化 Web 界面，特性包括:

- 🎨 **美观设计**: 渐变背景, 卡片布局
- 📱 **响应式**: 适配桌面/平板/手机
- 🔄 **时间范围切换**: 支持每日/每周/每月
- 🔄 **数据缓存**: 5分钟智能缓存
- 🔍 **实时搜索**: 显示项目详细信息
- ⭐ **星标展示**: 总星标和今日星标
- 🌐 **直链跳转**: 一键跳转到 GitHub 仓库

## 📊 测试

运行爬虫测试:

```bash
python3 test_scraper.py
```

测试输出:
- ✅ 获取仓库列表验证
- ✅ 数据字段完整性检查
- ✅ 仓库信息预览

## 🔧 配置

编辑 `config.py` 修改配置:

```python
# 调试模式
DEBUG = True

# Flask 服务器
HOST = '0.0.0.0'
PORT = 5000

# 爬虫配置
SCRAPER_TIMEOUT = 10  # 超时时间 (秒)
CACHE_DURATION = 300  # 缓存时长 (秒)
```

## 🐛 故障排除

### 问题1: ImportError: No module named 'requests'

**解决**:
```bash
pip install -r requirements.txt
```

### 问题2: 爬虫无法连接 GitHub

**原因**: 网络问题或 GitHub 反爬
**解决**:
- 检查网络连接
- 等待几分钟后重试
- 检查 IP 是否被限制

### 问题3: 端口 5000 已被占用

**解决**: 修改 `config.py` 中的 `PORT` 或使用:
```bash
PORT=8000 python3 app.py
```

## 📈 后续规划

- **阶段2**: 支持多个新闻源（如掘金、HackerNews 等）
- **阶段3**: 用户定制化订阅和推送
- **阶段4**: 数据库存储和历史查询
- **阶段5**: 用户认证和个性化推荐

## 📝 API 调用示例

### JavaScript

```javascript
// 获取每日热榜
fetch('/api/trending?since=daily')
  .then(res => res.json())
  .then(data => console.log(data.data))
```

### Python

```python
import requests

response = requests.get('http://localhost:5000/api/trending?since=daily')
data = response.json()
print(data['data'])
```

### cURL

```bash
curl http://localhost:5000/api/trending?since=daily
```

## 📄 许可证

MIT License

## 👨‍💻 开发者

News4Me Team

---

**最后更新**: 2024-03-11

