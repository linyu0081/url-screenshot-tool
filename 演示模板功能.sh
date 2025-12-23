#!/bin/bash
# 演示模板下载功能

echo "================================================"
echo "  🎯 模板下载功能演示"
echo "================================================"
echo ""

# 检查服务器
if lsof -i :8080 | grep -q Python; then
    echo "✅ 服务器正在运行"
else
    echo "❌ 服务器未运行，请先启动："
    echo "   python3 screenshot_server.py"
    exit 1
fi

echo ""
echo "📥 测试模板下载API..."
curl -s http://localhost:8080/api/template -o /tmp/downloaded_template.xlsx

if [ -f "/tmp/downloaded_template.xlsx" ]; then
    echo "✅ 模板下载成功"
    echo ""
    echo "📊 模板文件信息："
    file /tmp/downloaded_template.xlsx
    echo ""
    echo "📋 模板内容验证："
    python3 -c "
import openpyxl
wb = openpyxl.load_workbook('/tmp/downloaded_template.xlsx')
ws = wb.active
print(f'  工作表名: {ws.title}')
print(f'  列名(A1): {ws[\"A1\"].value}')
print(f'  列宽: {ws.column_dimensions[\"A\"].width}')
print(f'  示例URL数量: {ws.max_row - 1}')
print('')
print('  示例URL列表:')
for i in range(2, min(5, ws.max_row + 1)):
    url = ws[f'A{i}'].value
    if url:
        print(f'    {i-1}. {url}')
"
else
    echo "❌ 模板下载失败"
    exit 1
fi

echo ""
echo "================================================"
echo "  ✅ 功能验证完成！"
echo "================================================"
echo ""
echo "🌐 现在可以访问 http://localhost:8080"
echo "   点击 '📥 下载Excel模板' 按钮测试"
echo ""
echo "📝 使用流程："
echo "  1. 下载模板"
echo "  2. 填写URL（可以删除示例）"
echo "  3. 上传并截图"
echo "  4. 导出结果"
echo ""
