#!/usr/bin/env python3
"""
读取URL列表并自动截图
支持标记无法打开的链接
"""
import json
import os
import time
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException

def setup_driver():
    """设置Chrome driver"""
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # 注释掉以便看到浏览器
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')
    
    driver = webdriver.Chrome(options=chrome_options)
    driver.set_page_load_timeout(15)
    return driver

def normalize_url(url):
    """
    规范化URL，自动补充协议前缀
    """
    url = url.strip()
    
    # 如果已经有协议，直接返回
    if url.startswith('http://') or url.startswith('https://'):
        return url
    
    # 自动添加 https://
    return 'https://' + url

def take_screenshot(driver, url, output_path, max_retries=2):
    """
    打开URL并截图
    返回: (success: bool, error_message: str)
    """
    # 规范化URL
    url = normalize_url(url)
    
    for attempt in range(max_retries):
        try:
            print(f"  尝试 {attempt + 1}/{max_retries}: 访问 {url}")
            driver.get(url)
            
            # 等待页面加载
            time.sleep(3)
            
            # 检查页面标题，判断是否真的加载成功
            title = driver.title
            if not title or title.lower() in ['', 'error', '404']:
                print(f"  警告: 页面可能未正确加载 (title: {title})")
            
            # 截图
            driver.save_screenshot(output_path)
            print(f"  ✓ 截图成功: {output_path}")
            return True, None
            
        except TimeoutException:
            error_msg = "页面加载超时"
            print(f"  ✗ {error_msg}")
            if attempt == max_retries - 1:
                return False, error_msg
                
        except WebDriverException as e:
            error_msg = f"无法访问: {str(e)[:100]}"
            print(f"  ✗ {error_msg}")
            if attempt == max_retries - 1:
                return False, error_msg
                
        except Exception as e:
            error_msg = f"未知错误: {str(e)[:100]}"
            print(f"  ✗ {error_msg}")
            if attempt == max_retries - 1:
                return False, error_msg
        
        if attempt < max_retries - 1:
            time.sleep(2)
    
    return False, "所有重试失败"

def process_urls(urls_data):
    """处理URL列表"""
    # 创建输出目录
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    output_dir = f'screenshots_{timestamp}'
    os.makedirs(output_dir, exist_ok=True)
    
    driver = setup_driver()
    
    results = {
        'c_column': [],
        'g_column': [],
        'summary': {
            'c_success': 0,
            'c_failed': 0,
            'g_success': 0,
            'g_failed': 0
        }
    }
    
    # 处理C列URL
    print("\n" + "="*60)
    print("处理C列URL (对应E列截图)")
    print("="*60)
    
    c_urls = urls_data.get('c_column', [])
    for idx, url in enumerate(c_urls, 1):
        if not url or url.startswith('将') or url.startswith('例如'):
            continue
        
        # 显示原始URL和规范化后的URL
        normalized_url = normalize_url(url)
        print(f"\n[{idx}/{len(c_urls)}] C列URL:")
        if url != normalized_url:
            print(f"  原始: {url}")
            print(f"  规范: {normalized_url}")
        
        output_file = os.path.join(output_dir, f'E列_第{idx}行.png')
        
        success, error = take_screenshot(driver, url, output_file)
        
        results['c_column'].append({
            'row': idx,
            'url': url,
            'screenshot': output_file if success else None,
            'status': 'success' if success else 'failed',
            'error': error
        })
        
        if success:
            results['summary']['c_success'] += 1
        else:
            results['summary']['c_failed'] += 1
    
    # 处理G列URL
    print("\n" + "="*60)
    print("处理G列URL (对应H列截图)")
    print("="*60)
    
    g_urls = urls_data.get('g_column', [])
    for idx, url in enumerate(g_urls, 1):
        if not url or url.startswith('将') or url.startswith('例如'):
            continue
        
        # 显示原始URL和规范化后的URL
        normalized_url = normalize_url(url)
        print(f"\n[{idx}/{len(g_urls)}] G列URL:")
        if url != normalized_url:
            print(f"  原始: {url}")
            print(f"  规范: {normalized_url}")
        
        output_file = os.path.join(output_dir, f'H列_第{idx}行.png')
        
        success, error = take_screenshot(driver, url, output_file)
        
        results['g_column'].append({
            'row': idx,
            'url': url,
            'screenshot': output_file if success else None,
            'status': 'success' if success else 'failed',
            'error': error
        })
        
        if success:
            results['summary']['g_success'] += 1
        else:
            results['summary']['g_failed'] += 1
    
    driver.quit()
    
    # 保存结果
    result_file = os.path.join(output_dir, 'processing_results.json')
    with open(result_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    # 生成报告
    generate_report(results, output_dir)
    
    return results, output_dir

def generate_report(results, output_dir):
    """生成处理报告"""
    report_file = os.path.join(output_dir, 'report.txt')
    
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("="*60 + "\n")
        f.write("URL截图处理报告\n")
        f.write("="*60 + "\n\n")
        
        f.write("处理摘要:\n")
        f.write(f"  C列 (E列截图): {results['summary']['c_success']} 成功, {results['summary']['c_failed']} 失败\n")
        f.write(f"  G列 (H列截图): {results['summary']['g_success']} 成功, {results['summary']['g_failed']} 失败\n")
        f.write("\n")
        
        # C列详情
        f.write("-"*60 + "\n")
        f.write("C列URL处理详情:\n")
        f.write("-"*60 + "\n")
        for item in results['c_column']:
            status_icon = "✓" if item['status'] == 'success' else "✗"
            f.write(f"{status_icon} 第{item['row']}行: {item['url']}\n")
            if item['status'] == 'failed':
                f.write(f"   错误: {item['error']}\n")
            else:
                f.write(f"   截图: {item['screenshot']}\n")
            f.write("\n")
        
        # G列详情
        f.write("-"*60 + "\n")
        f.write("G列URL处理详情:\n")
        f.write("-"*60 + "\n")
        for item in results['g_column']:
            status_icon = "✓" if item['status'] == 'success' else "✗"
            f.write(f"{status_icon} 第{item['row']}行: {item['url']}\n")
            if item['status'] == 'failed':
                f.write(f"   错误: {item['error']}\n")
            else:
                f.write(f"   截图: {item['screenshot']}\n")
            f.write("\n")
    
    print(f"\n报告已保存: {report_file}")

def main():
    print("="*60)
    print("URL自动截图工具")
    print("="*60)
    print("\n使用说明:")
    print("1. 编辑 urls_input.json 文件")
    print("2. 将C列和G列的URL分别粘贴到对应位置")
    print("3. 运行本脚本")
    print("="*60)
    
    # 读取URL列表
    urls_file = 'urls_input.json'
    if not os.path.exists(urls_file):
        print(f"\n错误: 找不到 {urls_file}")
        print("请先创建该文件并填入URL")
        return
    
    with open(urls_file, 'r', encoding='utf-8') as f:
        urls_data = json.load(f)
    
    # 统计有效URL
    c_valid = sum(1 for url in urls_data.get('c_column', []) 
                  if url and not url.startswith('将') and not url.startswith('例如'))
    g_valid = sum(1 for url in urls_data.get('g_column', []) 
                  if url and not url.startswith('将') and not url.startswith('例如'))
    
    print(f"\n找到 {c_valid} 个C列URL, {g_valid} 个G列URL")
    
    if c_valid == 0 and g_valid == 0:
        print("\n警告: 没有找到有效的URL，请检查 urls_input.json 文件")
        return
    
    response = input("\n是否开始处理? (y/n): ")
    if response.lower() != 'y':
        print("已取消")
        return
    
    # 处理URL
    results, output_dir = process_urls(urls_data)
    
    # 打印摘要
    print("\n" + "="*60)
    print("处理完成!")
    print("="*60)
    print(f"C列 (E列截图): {results['summary']['c_success']}/{c_valid} 成功")
    print(f"G列 (H列截图): {results['summary']['g_success']}/{g_valid} 成功")
    print(f"\n截图保存在: {output_dir}/")
    
    # 列出失败的URL
    failed_urls = []
    for item in results['c_column'] + results['g_column']:
        if item['status'] == 'failed':
            failed_urls.append(f"{item['url']} - {item['error']}")
    
    if failed_urls:
        print("\n无法打开的URL:")
        for url in failed_urls:
            print(f"  ✗ {url}")
    
    print(f"\n详细报告: {output_dir}/report.txt")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
