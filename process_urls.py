#!/usr/bin/env python3
"""
使用OCR识别Excel表格中的URL并自动截图
"""
import os
import re
import time
import json
from PIL import Image
import pytesseract
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException

# 配置
SHEET_IMAGE = 'sheet_full_view.png'
OUTPUT_DIR = 'screenshots'
URLS_FILE = 'extracted_urls.json'

def extract_urls_from_image(image_path):
    """使用OCR从图片中提取URL"""
    print(f"正在从图片中提取文本: {image_path}")
    
    # 打开图片
    img = Image.open(image_path)
    
    # 使用OCR识别文本
    text = pytesseract.image_to_string(img, lang='eng+chi_sim')
    
    print("OCR识别的文本预览:")
    print(text[:500])
    print("\n" + "="*50 + "\n")
    
    # 提取URL（匹配http://或https://开头的链接）
    url_pattern = r'https?://[^\s\u4e00-\u9fff\(\)\[\]{}，。；：""''！？、]+'
    urls = re.findall(url_pattern, text)
    
    # 清理URL（移除末尾的标点符号）
    cleaned_urls = []
    for url in urls:
        url = url.rstrip('.,;:!?)]}\'"')
        if url and len(url) > 10:  # 过滤太短的URL
            cleaned_urls.append(url)
    
    return list(set(cleaned_urls))  # 去重

def extract_urls_by_columns(image_path):
    """尝试按列提取URL"""
    print(f"正在按列分析图片: {image_path}")
    
    img = Image.open(image_path)
    width, height = img.size
    
    # 粗略估计列的位置（需要根据实际截图调整）
    # 假设C列在20%-35%的位置，G列在55%-70%的位置
    c_col_region = (int(width * 0.20), 0, int(width * 0.35), height)
    g_col_region = (int(width * 0.55), 0, int(width * 0.70), height)
    
    # 提取C列
    c_col_img = img.crop(c_col_region)
    c_col_img.save('temp_c_col.png')
    c_text = pytesseract.image_to_string(c_col_img, lang='eng')
    
    # 提取G列
    g_col_img = img.crop(g_col_region)
    g_col_img.save('temp_g_col.png')
    g_text = pytesseract.image_to_string(g_col_img, lang='eng')
    
    # 从文本中提取URL
    url_pattern = r'https?://[^\s\u4e00-\u9fff]+'
    
    c_urls = re.findall(url_pattern, c_text)
    g_urls = re.findall(url_pattern, g_text)
    
    # 清理
    c_urls = [url.rstrip('.,;:!?)]}\'"') for url in c_urls if len(url) > 10]
    g_urls = [url.rstrip('.,;:!?)]}\'"') for url in g_urls if len(url) > 10]
    
    return {
        'c_column': c_urls,
        'g_column': g_urls
    }

def take_screenshot_of_url(driver, url, output_path, timeout=10):
    """打开URL并截图"""
    try:
        print(f"正在访问: {url}")
        driver.set_page_load_timeout(timeout)
        driver.get(url)
        
        # 等待页面加载
        time.sleep(3)
        
        # 截图
        driver.save_screenshot(output_path)
        print(f"截图已保存: {output_path}")
        return True
        
    except (TimeoutException, WebDriverException) as e:
        print(f"无法打开 {url}: {str(e)}")
        return False

def process_urls(urls_data):
    """处理URL列表并截图"""
    # 创建输出目录
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    # 设置Chrome选项
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # 无头模式
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = webdriver.Chrome(options=chrome_options)
    
    results = {
        'c_column': [],
        'g_column': []
    }
    
    # 处理C列URL
    print("\n处理C列URL...")
    for idx, url in enumerate(urls_data.get('c_column', []), 1):
        output_file = os.path.join(OUTPUT_DIR, f'c_column_{idx}.png')
        success = take_screenshot_of_url(driver, url, output_file)
        results['c_column'].append({
            'url': url,
            'screenshot': output_file if success else None,
            'status': 'success' if success else 'failed'
        })
    
    # 处理G列URL
    print("\n处理G列URL...")
    for idx, url in enumerate(urls_data.get('g_column', []), 1):
        output_file = os.path.join(OUTPUT_DIR, f'g_column_{idx}.png')
        success = take_screenshot_of_url(driver, url, output_file)
        results['g_column'].append({
            'url': url,
            'screenshot': output_file if success else None,
            'status': 'success' if success else 'failed'
        })
    
    driver.quit()
    
    # 保存结果
    with open('processing_results.json', 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    return results

def main():
    print("="*60)
    print("Excel表格URL自动截图工具")
    print("="*60)
    
    # 检查截图是否存在
    if not os.path.exists(SHEET_IMAGE):
        print(f"错误: 找不到表格截图文件 {SHEET_IMAGE}")
        return
    
    # 方法1: 直接提取所有URL
    print("\n方法1: 提取所有URL...")
    all_urls = extract_urls_from_image(SHEET_IMAGE)
    print(f"找到 {len(all_urls)} 个URL:")
    for url in all_urls:
        print(f"  - {url}")
    
    # 方法2: 按列提取
    print("\n方法2: 按列提取URL...")
    urls_by_column = extract_urls_by_columns(SHEET_IMAGE)
    print(f"C列找到 {len(urls_by_column['c_column'])} 个URL")
    print(f"G列找到 {len(urls_by_column['g_column'])} 个URL")
    
    # 保存提取的URL
    with open(URLS_FILE, 'w', encoding='utf-8') as f:
        json.dump(urls_by_column, f, ensure_ascii=False, indent=2)
    
    print(f"\nURL已保存到: {URLS_FILE}")
    
    # 询问是否继续处理
    response = input("\n是否开始自动打开URL并截图? (y/n): ")
    if response.lower() == 'y':
        print("\n开始处理URL...")
        results = process_urls(urls_by_column)
        
        # 打印摘要
        print("\n" + "="*60)
        print("处理完成!")
        print("="*60)
        print(f"C列: {sum(1 for r in results['c_column'] if r['status'] == 'success')}/{len(results['c_column'])} 成功")
        print(f"G列: {sum(1 for r in results['g_column'] if r['status'] == 'success')}/{len(results['g_column'])} 成功")
        
        # 显示失败的URL
        failed = []
        for r in results['c_column'] + results['g_column']:
            if r['status'] == 'failed':
                failed.append(r['url'])
        
        if failed:
            print("\n无法打开的URL:")
            for url in failed:
                print(f"  - {url}")
    else:
        print("已取消处理")

if __name__ == '__main__':
    main()
