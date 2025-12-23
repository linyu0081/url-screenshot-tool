#!/bin/bash
# 验证新增的错误检测

echo "================================================"
echo "  🧪 验证新增错误检测"
echo "================================================"
echo ""

echo "📋 本次新增的错误检测："
echo ""
echo "1️⃣  HTTP2协议错误"
echo "   测试URL: www.bjhkm.com"
echo "   错误特征: ERR_HTTP2_PROTOCOL_ERROR"
echo "   预期结果: '无法访问此网站'"
echo ""
echo "2️⃣  安全系统拦截"
echo "   测试URL: www.xinyinte.com"
echo "   错误特征: Access Denied + blocked by security system"
echo "   预期结果: '访问被安全系统拦截(403)'"
echo ""

echo "================================================"
echo "  📊 完整测试覆盖"
echo "================================================"
echo ""
echo "支持的错误类型（共26种）："
echo ""
echo "🔴 Chrome错误页面 (14种)"
echo "  • DNS解析失败"
echo "  • 连接被拒绝/超时/关闭/重置"
echo "  • 网络异常"
echo "  • HTTP2协议错误 ⭐ 新增"
echo "  • 网页无法连接 ⭐ 新增"
echo ""
echo "🔴 HTTP错误 (5种)"
echo "  • 403/404/500/502/503"
echo ""
echo "🔴 安全拦截 (7种) ⭐ 新增"
echo "  • Access Denied"
echo "  • Security System Block"
echo "  • Error Code: 403"
echo ""

echo "================================================"
echo "  🚀 快速测试"
echo "================================================"
echo ""

# 检查服务器
if lsof -i :8080 | grep -q Python; then
    echo "✅ 服务器运行中"
else
    echo "⚠️  服务器未运行，正在启动..."
    cd /Users/linyu/CodeBuddy/testdomain
    python3 screenshot_server.py > /dev/null 2>&1 &
    sleep 3
    echo "✅ 服务器已启动"
fi

echo ""
echo "📄 检查测试文件..."
if [ -f "/Users/linyu/CodeBuddy/testdomain/测试URL列表_完整版.xlsx" ]; then
    echo "✅ 完整测试文件已准备"
else
    echo "⚠️  正在创建测试文件..."
    cd /Users/linyu/CodeBuddy/testdomain
    python3 create_test_excel_final.py
fi

echo ""
echo "================================================"
echo "  ✅ 准备完成！"
echo "================================================"
echo ""
echo "🌐 访问地址: http://localhost:8080"
echo ""
echo "📝 测试步骤："
echo "  1. 上传 '测试URL列表_完整版.xlsx'"
echo "  2. 点击 '开始截图'"
echo "  3. 验证结果："
echo ""
echo "     ✅ www.baidu.com → 成功 + 截图"
echo "     ✅ www.github.com → 成功 + 截图"
echo "     ❌ www.bjhkm.com → '无法访问此网站'"
echo "     ❌ www.xinyinte.com → '访问被安全系统拦截(403)'"
echo "     ❌ 其他错误URL → 对应错误信息"
echo ""
echo "  4. 导出Excel验证图片嵌入"
echo ""
echo "================================================"
echo ""
