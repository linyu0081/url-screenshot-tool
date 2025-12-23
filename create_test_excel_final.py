#!/usr/bin/env python3
"""创建最终测试Excel文件，包含所有错误场景"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

# 创建工作簿
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "测试URL列表"

# 设置表头
ws['A1'] = 'URL'
ws['B1'] = '预期结果'
ws['A1'].font = Font(bold=True, size=12, color="FFFFFF")
ws['B1'].font = Font(bold=True, size=12, color="FFFFFF")
ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
ws['B1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")

# 测试URL列表 (包含正常URL和各种错误情况)
test_data = [
    ('https://www.baidu.com', '✅ 成功截图'),
    ('https://www.github.com', '✅ 成功截图'),
    ('https://www.bjhkm.com', '❌ 无法访问此网站 (HTTP2协议错误)'),
    ('https://www.xinyinte.com', '❌ 访问被安全系统拦截(403)'),
    ('https://thisdomaindoesnotexist12345.com', '❌ 无法访问此网站 (域名不存在)'),
    ('https://httpstat.us/403', '❌ 无权访问(403)'),
    ('https://httpstat.us/404', '❌ 页面不存在(404)'),
    ('https://httpstat.us/500', '❌ 服务器错误(500)'),
]

# 填充数据
for idx, (url, expected) in enumerate(test_data, start=2):
    ws[f'A{idx}'] = url
    ws[f'B{idx}'] = expected
    ws[f'A{idx}'].alignment = Alignment(vertical='center')
    ws[f'B{idx}'].alignment = Alignment(vertical='center')
    
    # 给预期结果设置颜色
    if '✅' in expected:
        ws[f'B{idx}'].fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    else:
        ws[f'B{idx}'].fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")

# 设置列宽
ws.column_dimensions['A'].width = 50
ws.column_dimensions['B'].width = 45

# 保存文件
wb.save('测试URL列表_完整版.xlsx')
print("✓ 测试Excel文件已创建: 测试URL列表_完整版.xlsx")
print(f"  包含 {len(test_data)} 个测试URL")
print("\n测试场景:")
print("  1. ✅ 正常网站 (百度、GitHub)")
print("  2. ❌ HTTP2协议错误 (www.bjhkm.com)")
print("  3. ❌ 安全系统拦截 (www.xinyinte.com)")
print("  4. ❌ 域名不存在")
print("  5. ❌ HTTP 403/404/500 错误")
print("\n共测试 {} 个URL，预期 2 个成功，{} 个失败".format(len(test_data), len(test_data) - 2))
