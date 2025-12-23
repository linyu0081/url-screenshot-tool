#!/bin/bash
# 快速验证新功能脚本

echo "================================================"
echo "  🧪 URL截图工具 - 功能验证"
echo "================================================"
echo ""

# 检查服务器是否运行
echo "📡 检查服务器状态..."
if lsof -i :8080 | grep -q Python; then
    echo "✓ 服务器正在运行 (端口8080)"
else
    echo "❌ 服务器未运行"
    echo "   启动命令: python3 screenshot_server.py"
    exit 1
fi

echo ""
echo "📦 检查依赖..."
python3 -c "import openpyxl; import PIL; print('✓ openpyxl 和 Pillow 已安装')" 2>/dev/null || {
    echo "❌ 缺少依赖"
    echo "   安装命令: pip3 install openpyxl Pillow"
    exit 1
}

echo ""
echo "📄 检查测试文件..."
if [ -f "测试URL列表_含错误.xlsx" ]; then
    echo "✓ 测试文件存在"
else
    echo "⚠️  测试文件不存在"
    echo "   创建测试文件: python3 create_test_excel.py"
fi

echo ""
echo "📁 检查截图目录..."
if [ -d "screenshots_temp" ]; then
    count=$(ls -1 screenshots_temp/*.png 2>/dev/null | wc -l)
    echo "✓ 截图目录存在 (当前 $count 个截图)"
else
    echo "⚠️  截图目录不存在 (将自动创建)"
fi

echo ""
echo "================================================"
echo "  ✅ 验证完成!"
echo "================================================"
echo ""
echo "🚀 访问地址: http://localhost:8080"
echo ""
echo "📋 测试步骤:"
echo "  1. 浏览器打开上述地址"
echo "  2. 上传 '测试URL列表_含错误.xlsx'"
echo "  3. 点击 '开始截图'"
echo "  4. 观察错误处理和SSL证书处理"
echo "  5. 点击 '导出Excel' 验证图片插入"
echo ""
echo "📚 详细说明:"
echo "  - 功能更新说明.md"
echo "  - 测试新功能.md"
echo "  - 更新总结.md"
echo ""
