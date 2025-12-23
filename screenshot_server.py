#!/usr/bin/env python3
"""
URL截图服务器
提供Web界面和API接口，支持批量截图
"""
from flask import Flask, render_template, request, jsonify, send_from_directory
from flask_cors import CORS
import os
import time
import base64
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import threading
import json
import openpyxl
from openpyxl.drawing.image import Image as XLImage
from io import BytesIO
from PIL import Image as PILImage

app = Flask(__name__)
CORS(app)

# 全局变量
screenshot_queue = []
processing_status = {
    'is_processing': False,
    'current_index': 0,
    'total': 0,
    'current_url': '',
    'results': []
}

# 创建截图目录
SCREENSHOT_DIR = 'screenshots_temp'
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

def setup_driver():
    """设置Chrome driver"""
    chrome_options = Options()
    chrome_options.add_argument('--headless')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    # 忽略证书错误
    chrome_options.add_argument('--ignore-certificate-errors')
    chrome_options.add_argument('--ignore-ssl-errors')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(15)
    return driver

def normalize_url(url):
    """规范化URL"""
    url = url.strip()
    if not url:
        return ''
    if url.startswith('http://') or url.startswith('https://'):
        return url
    return 'https://' + url

def take_screenshot(driver, url, output_path, max_retries=2):
    """截图函数 - 改进版：处理SSL证书错误和HTTP状态码"""
    url = normalize_url(url)
    
    for attempt in range(max_retries):
        try:
            driver.get(url)
            
            # 检查是否有SSL证书警告页面
            try:
                # 等待一下看是否出现"高级"按钮
                advanced_button = WebDriverWait(driver, 2).until(
                    EC.presence_of_element_located((By.ID, "details-button"))
                )
                # 点击"高级"按钮
                advanced_button.click()
                time.sleep(0.5)
                
                # 点击"继续前往"链接
                proceed_link = WebDriverWait(driver, 2).until(
                    EC.presence_of_element_located((By.ID, "proceed-link"))
                )
                proceed_link.click()
                print(f"✓ 已处理SSL证书警告: {url}")
            except:
                # 没有SSL警告，正常继续
                pass
            
            # 等待页面加载
            time.sleep(3)
            
            # 检查是否是Chrome错误页面（无法访问）
            page_source = driver.page_source.lower()
            
            # 检测Chrome错误页面
            chrome_error_indicators = [
                'err_name_not_resolved',
                'err_connection_refused', 
                'err_connection_timed_out',
                'err_connection_closed',
                'err_connection_reset',
                'err_network_changed',
                'err_internet_disconnected',
                'err_http2_protocol_error',  # HTTP2协议错误
                'dns_probe_finished_nxdomain',
                'this site can\'t be reached',
                '无法访问此网站',
                '找不到此网页',
                '网页可能暂时无法连接',
                '它已永久性地移动到了新网址'
            ]
            
            for indicator in chrome_error_indicators:
                if indicator in page_source[:1500]:
                    # 这是Chrome错误页面，不要截图
                    return False, None, '无法访问此网站'
            
            # 检查HTTP状态码（通过JavaScript）
            status_code = driver.execute_script(
                "return window.performance.getEntries()[0]?.responseStatus || 200"
            )
            
            # 检查是否是错误页面
            page_title = driver.title.lower()
            
            # 检测常见的HTTP错误页面
            error_indicators = [
                ('403', '403 forbidden', '无权访问'),
                ('404', '404 not found', '页面不存在'),
                ('500', '500 internal server error', '服务器错误'),
                ('502', '502 bad gateway', '网关错误'),
                ('503', '503 service unavailable', '服务不可用'),
            ]
            
            for code, keyword, msg in error_indicators:
                if (code in page_title or keyword in page_title or 
                    code in page_source[:500] or keyword in page_source[:500]):
                    return False, None, f'{msg}({code})'
            
            # 检测安全拦截页面（Access Denied等）
            security_block_indicators = [
                'access denied',
                'blocked by the security system',
                'your request has been blocked',
                '您的请求已被阻止',
                '安全系统拦截',
                'error code: 403',
                'error code:403',
            ]
            
            for indicator in security_block_indicators:
                if indicator in page_source[:1500]:
                    return False, None, '访问被安全系统拦截(403)'
            
            # 成功访问，进行截图
            driver.save_screenshot(output_path)
            
            # 转换为base64
            with open(output_path, 'rb') as f:
                img_data = f.read()
                base64_data = base64.b64encode(img_data).decode('utf-8')
            
            return True, f'data:image/png;base64,{base64_data}', None
            
        except TimeoutException:
            if attempt == max_retries - 1:
                return False, None, '页面加载超时'
        except WebDriverException as e:
            error_msg = str(e)
            if 'net::ERR_NAME_NOT_RESOLVED' in error_msg:
                return False, None, '域名无法解析'
            elif 'net::ERR_CONNECTION_REFUSED' in error_msg:
                return False, None, '连接被拒绝'
            elif 'net::ERR_CONNECTION_TIMED_OUT' in error_msg:
                return False, None, '连接超时'
            elif 'net::ERR_CONNECTION_CLOSED' in error_msg:
                return False, None, '连接已关闭'
            elif 'net::ERR_CONNECTION_RESET' in error_msg:
                return False, None, '连接被重置'
            elif attempt == max_retries - 1:
                return False, None, f'无法访问: {error_msg[:50]}'
        except Exception as e:
            if attempt == max_retries - 1:
                return False, None, f'未知错误: {str(e)[:50]}'
        
        if attempt < max_retries - 1:
            time.sleep(2)
    
    return False, None, '所有重试失败'

def process_screenshots():
    """后台处理截图任务"""
    global processing_status, screenshot_queue
    
    processing_status['is_processing'] = True
    processing_status['current_index'] = 0
    processing_status['total'] = len(screenshot_queue)
    processing_status['results'] = []
    
    driver = setup_driver()
    
    try:
        for i, item in enumerate(screenshot_queue):
            processing_status['current_index'] = i + 1
            processing_status['current_url'] = item['url']
            
            # 截图
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S_%f')
            filename = f'screenshot_{i+1}_{timestamp}.png'
            filepath = os.path.join(SCREENSHOT_DIR, filename)
            
            success, screenshot_data, error = take_screenshot(
                driver, item['url'], filepath
            )
            
            result = {
                'index': i + 1,
                'url': item['url'],
                'status': 'success' if success else 'error',
                'screenshot': screenshot_data if success else None,
                'error': error if not success else '',
                'filepath': filepath if success else None
            }
            
            processing_status['results'].append(result)
            
            time.sleep(0.5)
    
    finally:
        driver.quit()
        processing_status['is_processing'] = False
        processing_status['current_url'] = ''

@app.route('/')
def index():
    """主页"""
    return send_from_directory('.', 'screenshot_web.html')

@app.route('/api/upload', methods=['POST'])
def upload_urls():
    """接收URL列表"""
    global screenshot_queue
    
    data = request.json
    urls = data.get('urls', [])
    
    if not urls:
        return jsonify({'error': '没有URL数据'}), 400
    
    screenshot_queue = [{'url': normalize_url(url)} for url in urls if url.strip()]
    
    return jsonify({
        'success': True,
        'count': len(screenshot_queue)
    })

@app.route('/api/start', methods=['POST'])
def start_processing():
    """开始处理截图"""
    global processing_status
    
    if processing_status['is_processing']:
        return jsonify({'error': '正在处理中'}), 400
    
    if not screenshot_queue:
        return jsonify({'error': '没有待处理的URL'}), 400
    
    # 在新线程中处理
    thread = threading.Thread(target=process_screenshots)
    thread.start()
    
    return jsonify({'success': True})

@app.route('/api/status', methods=['GET'])
def get_status():
    """获取处理状态"""
    return jsonify(processing_status)

@app.route('/api/results', methods=['GET'])
def get_results():
    """获取处理结果"""
    return jsonify({
        'results': processing_status['results']
    })

@app.route('/api/export', methods=['POST'])
def export_excel():
    """导出Excel文件，包含截图"""
    try:
        results = processing_status['results']
        if not results:
            return jsonify({'error': '没有可导出的数据'}), 400
        
        # 创建Excel工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "截图结果"
        
        # 设置表头
        ws['A1'] = '序号'
        ws['B1'] = 'URL'
        ws['C1'] = '状态'
        ws['D1'] = '截图'
        
        # 设置表头样式
        from openpyxl.styles import Font, Alignment, PatternFill
        header_font = Font(bold=True, size=12)
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_alignment = Alignment(horizontal='center', vertical='center')
        
        for cell in ['A1', 'B1', 'C1', 'D1']:
            ws[cell].font = Font(bold=True, size=12, color="FFFFFF")
            ws[cell].fill = header_fill
            ws[cell].alignment = header_alignment
        
        # 设置列宽
        ws.column_dimensions['A'].width = 8
        ws.column_dimensions['B'].width = 50
        ws.column_dimensions['C'].width = 25
        ws.column_dimensions['D'].width = 45  # 增加截图列宽度
        
        # 填充数据
        row_height_pixels = 135  # 行高（像素）
        
        for idx, result in enumerate(results, start=2):
            ws[f'A{idx}'] = result['index']
            ws[f'B{idx}'] = result['url']
            
            # 状态列
            if result['status'] == 'success':
                ws[f'C{idx}'] = '成功'
                ws[f'C{idx}'].fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            else:
                ws[f'C{idx}'] = f"失败: {result.get('error', '未知错误')}"
                ws[f'C{idx}'].fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            
            # 设置行高（Excel行高单位是点，1点约等于1.333像素）
            ws.row_dimensions[idx].height = row_height_pixels
            
            # 插入截图
            if result['status'] == 'success' and result.get('filepath'):
                try:
                    # 读取并调整图片大小
                    img_path = result['filepath']
                    if os.path.exists(img_path):
                        pil_img = PILImage.open(img_path)
                        
                        # 缩放图片以适应Excel单元格
                        # Excel列宽45约等于330像素，行高135点
                        max_width = 320
                        max_height = 180
                        pil_img.thumbnail((max_width, max_height), PILImage.Resampling.LANCZOS)
                        
                        # 保存到临时缓冲区
                        img_buffer = BytesIO()
                        pil_img.save(img_buffer, format='PNG')
                        img_buffer.seek(0)
                        
                        # 添加到Excel - 使用oneCellAnchor让图片跟随单元格
                        xl_img = XLImage(img_buffer)
                        
                        # 设置图片位置，让它完全在单元格内
                        # anchor格式: 'D2' 表示从D2单元格开始
                        cell_ref = f'D{idx}'
                        xl_img.anchor = cell_ref
                        
                        # 获取图片实际尺寸并调整
                        img_width = pil_img.width
                        img_height = pil_img.height
                        
                        # 设置图片宽度和高度（以像素为单位）
                        xl_img.width = img_width
                        xl_img.height = img_height
                        
                        ws.add_image(xl_img)
                        
                except Exception as e:
                    print(f"插入截图失败: {e}")
                    ws[f'D{idx}'] = '截图插入失败'
            
            # 设置单元格对齐
            for cell in [f'A{idx}', f'B{idx}', f'C{idx}']:
                ws[cell].alignment = Alignment(vertical='center', wrap_text=True)
        
        # 保存Excel文件
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        export_filename = f'screenshots_export_{timestamp}.xlsx'
        export_path = os.path.join(SCREENSHOT_DIR, export_filename)
        
        wb.save(export_path)
        
        return jsonify({
            'success': True,
            'filename': export_filename,
            'download_url': f'/api/download/{export_filename}'
        })
        
    except Exception as e:
        return jsonify({'error': f'导出失败: {str(e)}'}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    """下载导出的Excel文件"""
    return send_from_directory(SCREENSHOT_DIR, filename, as_attachment=True)

@app.route('/api/template', methods=['GET'])
def download_template():
    """导出URL模板Excel文件"""
    try:
        from openpyxl.styles import Font, Alignment, PatternFill
        
        # 创建Excel工作簿
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "URL列表"
        
        # 设置表头
        ws['A1'] = 'url'
        
        # 设置表头样式
        ws['A1'].font = Font(bold=True, size=12, color="FFFFFF")
        ws['A1'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
        
        # 设置列宽
        ws.column_dimensions['A'].width = 60
        
        # 添加一些示例（可选）
        examples = [
            'https://www.example.com',
            'https://www.baidu.com',
            'www.github.com'
        ]
        
        for idx, example in enumerate(examples, start=2):
            ws[f'A{idx}'] = example
            ws[f'A{idx}'].font = Font(color="999999", italic=True)
            ws[f'A{idx}'].alignment = Alignment(vertical='center')
        
        # 保存模板文件
        template_filename = 'URL截图模板.xlsx'
        template_path = os.path.join(SCREENSHOT_DIR, template_filename)
        
        wb.save(template_path)
        
        return send_from_directory(SCREENSHOT_DIR, template_filename, as_attachment=True, download_name='URL截图模板.xlsx')
        
    except Exception as e:
        return jsonify({'error': f'模板生成失败: {str(e)}'}), 500

@app.route('/screenshots/<filename>')
def get_screenshot(filename):
    """获取截图文件"""
    return send_from_directory(SCREENSHOT_DIR, filename)

if __name__ == '__main__':
    print("="*60)
    print("URL截图服务器启动")
    print("="*60)
    print("\n访问地址: http://localhost:8080")
    print("\n按 Ctrl+C 停止服务器")
    print("="*60)
    
    app.run(debug=True, host='0.0.0.0', port=8080)
