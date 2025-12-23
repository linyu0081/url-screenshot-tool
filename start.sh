#!/bin/bash
# URL截图工具启动脚本

echo "======================================================"
echo "URL批量截图工具 - Web版"
echo "======================================================"
echo ""

# 检查依赖
echo "检查依赖..."
pip3 show flask > /dev/null 2>&1
if [ $? -ne 0 ]; then
    echo "正在安装依赖..."
    pip3 install -r requirements.txt
fi

echo ""
echo "启动服务器..."
echo "访问地址: http://localhost:8080"
echo ""
echo "按 Ctrl+C 停止服务器"
echo "======================================================"
echo ""

# 启动服务器
python3 screenshot_server.py
