#!/bin/bash

# News4Me 启动脚本

echo "=========================================="
echo "🚀 News4Me - 启动脚本"
echo "=========================================="
echo ""

# 检查 Python 版本
if ! command -v python3 &> /dev/null; then
    echo "❌ 错误: 未找到 Python 3"
    exit 1
fi

echo "✅ Python 版本:"
python3 --version

# 检查并安装依赖
if [ ! -d "venv" ]; then
    echo ""
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
fi

echo ""
echo "🔌 激活虚拟环境..."
source venv/bin/activate

echo ""
echo "📥 安装依赖..."
pip install -r requirements.txt

echo ""
echo "🧪 运行测试..."
python3 test_scraper.py

if [ $? -eq 0 ]; then
    echo ""
    echo "✅ 测试通过! 启动应用..."
    echo ""
    echo "=========================================="
    echo "🌐 应用已启动: http://localhost:5000"
    echo "=========================================="
    echo ""
    python3 app.py
else
    echo ""
    echo "❌ 测试失败! 请检查环境"
    exit 1
fi

