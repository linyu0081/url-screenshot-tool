#!/bin/bash
# 测试两个问题的修复情况

echo "================================================"
echo "  🧪 测试问题修复"
echo "================================================"
echo ""

# 检查服务器
echo "📡 检查服务器状态..."
if lsof -i :8080 | grep -q Python; then
    echo "✅ 服务器正在运行"
else
    echo "❌ 服务器未运行，正在启动..."
    cd /Users/linyu/CodeBuddy/testdomain
    python3 screenshot_server.py > /dev/null 2>&1 &
    sleep 3
    echo "✅ 服务器已启动"
fi

echo ""
echo "📄 检查测试文件..."
if [ -f "测试URL列表_含无法访问.xlsx" ]; then
    echo "✅ 测试文件存在"
else
    echo "⚠️  测试文件不存在，正在创建..."
    python3 create_test_excel_v2.py
fi

echo ""
echo "================================================"
echo "  📋 测试说明"
echo "================================================"
echo ""
echo "本次修复了两个问题："
echo ""
echo "1️⃣  无法访问的网站不再截图"
echo "   测试URL: thisdomaindoesnotexist12345.com"
echo "   预期结果: 显示 '无法访问此网站'，无截图"
echo ""
echo "2️⃣  Excel图片嵌入单元格"
echo "   测试方法: 导出Excel后查看图片位置"
echo "   预期结果: 图片在单元格内，不悬浮"
echo ""
echo "================================================"
echo "  🚀 测试步骤"
echo "================================================"
echo ""
echo "1. 访问: http://localhost:8080"
echo ""
echo "2. 上传测试文件: 测试URL列表_含无法访问.xlsx"
echo ""
echo "3. 点击'开始截图'，观察结果："
echo "   • 百度、GitHub → 成功 + 截图"
echo "   • 域名不存在 → 失败 '无法访问此网站'"
echo "   • 403/404/500 → 失败 + 具体错误"
echo ""
echo "4. 点击'导出Excel'，打开文件验证："
echo "   • 图片是否在单元格内"
echo "   • 图片大小是否合适"
echo "   • 成功行是绿色，失败行是红色"
echo ""
echo "================================================"
echo "  ✅ 准备就绪！"
echo "================================================"
echo ""
