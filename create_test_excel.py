#!/usr/bin/env python3
"""创建测试Excel文件,包含正常和异常URL"""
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
    'https://httpstat.us/403',  # 403错误
    'https://httpstat.us/404',  # 404错误
    'https://httpstat.us/500',  # 500错误
    'https://expired.badssl.com/',  # SSL证书过期
    'https://self-signed.badssl.com/',  # 自签名证书
    'https://wrong.host.badssl.com/',  # 错误的证书主机
]

# 填充数据
for idx, url in enumerate(test_urls, start=2):
    ws[f'A{idx}'] = url
    ws[f'A{idx}'].alignment = Alignment(vertical='center')

# 设置列宽
ws.column_dimensions['A'].width = 50

# 保存文件
wb.save('测试URL列表_含错误.xlsx')
print("✓ 测试Excel文件已创建: 测试URL列表_含错误.xlsx")
print(f"  包含 {len(test_urls)} 个测试URL (正常和各种错误情况)")
