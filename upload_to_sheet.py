#!/usr/bin/env python3
"""
将截图上传到腾讯文档表格
使用Selenium模拟手动插入图片操作
"""
import os
import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

# 腾讯文档地址
SHEET_URL = "https://doc.weixin.qq.com/sheet/e3_AT8AwwaIADECNApuPx6hySRO3Hore?scode=AJEAIQdfAAoMhCKCK0AT8AwwaIADE&newPad=1&newPadType=clone&tab"

def setup_driver():
    """设置Chrome driver（非无头模式，可以看到操作过程）"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = webdriver.Chrome(options=chrome_options)
    return driver

def wait_for_user_login(driver):
    """等待用户登录腾讯文档"""
    print("\n" + "="*60)
    print("请在浏览器中登录腾讯文档")
    print("="*60)
    print("操作步骤：")
    print("1. 浏览器会自动打开腾讯文档")
    print("2. 如果需要登录，请完成登录")
    print("3. 确认表格已加载完成")
    print("4. 回到终端按回车继续")
    print("="*60)
    
    input("\n按回车继续...")

def click_cell(driver, col, row):
    """
    点击指定单元格
    col: 列名（如 'E', 'H'）
    row: 行号（从1开始）
    """
    try:
        # 方法1: 通过JavaScript定位并点击
        script = f"""
        // 尝试通过不同方式定位单元格
        const cellAddress = '{col}{row}';
        
        // 方法1: 通过aria-label
        let cell = document.querySelector(`[aria-label*="${cellAddress}"]`);
        
        // 方法2: 通过data属性
        if (!cell) {{
            const colIndex = '{col}'.charCodeAt(0) - 65;  // A=0, B=1, C=2...
            const rowIndex = {row} - 1;
            cell = document.querySelector(`[data-col="${colIndex}"][data-row="${rowIndex}"]`);
        }}
        
        if (cell) {{
            cell.click();
            cell.scrollIntoView({{ behavior: 'smooth', block: 'center' }});
            return true;
        }}
        return false;
        """
        
        result = driver.execute_script(script)
        if result:
            print(f"  ✓ 已点击单元格 {col}{row}")
            time.sleep(0.5)
            return True
        else:
            print(f"  ✗ 无法定位单元格 {col}{row}")
            return False
            
    except Exception as e:
        print(f"  ✗ 点击单元格失败: {e}")
        return False

def insert_image_to_cell(driver, image_path, col, row):
    """
    在指定单元格插入图片
    """
    try:
        print(f"\n插入图片到 {col}{row}: {image_path}")
        
        # 1. 点击目标单元格
        if not click_cell(driver, col, row):
            return False
        
        time.sleep(1)
        
        # 2. 右键菜单插入图片（通过快捷键）
        # 腾讯文档可能支持：插入 -> 图片
        print("  等待手动插入图片...")
        print(f"  请在表格中右键点击单元格 {col}{row}")
        print("  选择 '插入' -> '图片'")
        print("  然后选择文件:", os.path.abspath(image_path))
        
        input("  完成后按回车继续...")
        
        return True
        
    except Exception as e:
        print(f"  ✗ 插入图片失败: {e}")
        return False

def auto_insert_images_interactive(driver, results_file):
    """
    交互式插入图片（半自动）
    """
    # 读取处理结果
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    print("\n" + "="*60)
    print("开始插入图片到表格")
    print("="*60)
    
    # 处理C列（E列截图）
    print("\n处理E列图片（C列URL的截图）...")
    for item in results.get('c_column', []):
        if item['status'] == 'success' and item['screenshot']:
            row = item['row']
            image_path = item['screenshot']
            
            if not os.path.exists(image_path):
                print(f"  ✗ 截图文件不存在: {image_path}")
                continue
            
            insert_image_to_cell(driver, image_path, 'E', row)
    
    # 处理G列（H列截图）
    print("\n处理H列图片（G列URL的截图）...")
    for item in results.get('g_column', []):
        if item['status'] == 'success' and item['screenshot']:
            row = item['row']
            image_path = item['screenshot']
            
            if not os.path.exists(image_path):
                print(f"  ✗ 截图文件不存在: {image_path}")
                continue
            
            insert_image_to_cell(driver, image_path, 'H', row)
    
    print("\n" + "="*60)
    print("所有图片处理完成")
    print("="*60)

def main():
    print("="*60)
    print("腾讯文档图片上传工具（交互式）")
    print("="*60)
    
    # 查找最新的截图目录
    screenshot_dirs = [d for d in os.listdir('.') if d.startswith('screenshots_')]
    if not screenshot_dirs:
        print("\n错误: 未找到截图目录")
        print("请先运行 screenshot_urls.py 生成截图")
        return
    
    latest_dir = sorted(screenshot_dirs)[-1]
    results_file = os.path.join(latest_dir, 'processing_results.json')
    
    if not os.path.exists(results_file):
        print(f"\n错误: 未找到结果文件 {results_file}")
        return
    
    print(f"\n将使用截图目录: {latest_dir}")
    
    # 设置浏览器
    driver = setup_driver()
    
    try:
        # 打开腾讯文档
        print(f"\n正在打开腾讯文档...")
        driver.get(SHEET_URL)
        
        # 等待用户登录
        wait_for_user_login(driver)
        
        # 开始插入图片
        auto_insert_images_interactive(driver, results_file)
        
        print("\n提示: 浏览器将保持打开状态，请检查结果")
        input("检查完成后按回车关闭浏览器...")
        
    except KeyboardInterrupt:
        print("\n\n用户中断")
    except Exception as e:
        print(f"\n错误: {e}")
        import traceback
        traceback.print_exc()
    finally:
        driver.quit()

if __name__ == '__main__':
    main()
