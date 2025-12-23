#!/usr/bin/env python3
"""创建测试Excel文件,包含正常和异常URL（包括无法访问的网站）"""
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill

# 创建工作簿
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "测试URL列表"

# 设置表头
ws['A1'] = 'URL'
ws['A1'].font = Font(bold=True, size=12)
ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
ws['A1'].font = Font(bold=True, size=12, color="FFFFFF")

# 测试URL列表 (包含正常URL和各种错误情况)
test_urls = [
    'https://www.baidu.com',  # 正常
    'https://www.github.com',  # 正常
    'https://thisdomaindoesnotexist12345.com',  # 域名不存在（无法访问）
    'https://192.168.255.255',  # 无法访问的IP
    'https://httpstat.us/403',  # 403错误
    'https://httpstat.us/404',  # 404错误
    'https://httpstat.us/500',  # 500错误
]

# 填充数据
for idx, url in enumerate(test_urls, start=2):
    ws[f'A{idx}'] = url
    ws[f'A{idx}'].alignment = Alignment(vertical='center')

# 设置列宽
ws.column_dimensions['A'].width = 50

# 保存文件
wb.save('测试URL列表_含无法访问.xlsx')
print("✓ 测试Excel文件已创建: 测试URL列表_含无法访问.xlsx")
print(f"  包含 {len(test_urls)} 个测试URL")
print("\n测试场景:")
print("  1. 正常网站 (百度、GitHub)")
print("  2. 域名不存在 (无法访问)")
print("  3. 无法访问的IP地址")
print("  4. HTTP 403/404/500 错误")
