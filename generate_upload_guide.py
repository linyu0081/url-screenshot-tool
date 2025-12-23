#!/usr/bin/env python3
"""
生成图片上传指南和HTML预览
提供最便捷的上传方式
"""
import json
import os
import base64
from datetime import datetime

def generate_html_preview(results_file, screenshots_dir, output_file='上传预览.html'):
    """生成HTML预览页面，可以直接复制图片"""
    
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    html_content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>图片上传预览</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
            background: #f5f5f5;
        }
        h1 {
            color: #333;
            border-bottom: 3px solid #4CAF50;
            padding-bottom: 10px;
        }
        .instructions {
            background: #fff;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .instructions h2 {
            color: #4CAF50;
            margin-top: 0;
        }
        .instructions ol {
            line-height: 1.8;
        }
        .instructions strong {
            color: #d32f2f;
        }
        .section {
            background: #fff;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 20px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }
        .section h2 {
            color: #1976D2;
            margin-top: 0;
        }
        .image-item {
            border: 2px solid #ddd;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 20px;
            background: #fafafa;
            transition: all 0.3s;
        }
        .image-item:hover {
            border-color: #4CAF50;
            box-shadow: 0 4px 8px rgba(76,175,80,0.2);
        }
        .image-item h3 {
            margin: 0 0 10px 0;
            color: #333;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .cell-badge {
            background: #4CAF50;
            color: white;
            padding: 4px 12px;
            border-radius: 4px;
            font-size: 14px;
            font-weight: bold;
        }
        .image-item .url {
            color: #666;
            font-size: 14px;
            margin-bottom: 10px;
            word-break: break-all;
        }
        .image-item img {
            max-width: 100%;
            height: auto;
            border: 1px solid #ddd;
            border-radius: 4px;
            cursor: pointer;
            display: block;
            margin: 10px 0;
        }
        .image-item img:hover {
            border-color: #4CAF50;
        }
        .copy-btn {
            background: #4CAF50;
            color: white;
            border: none;
            padding: 10px 20px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
            margin-top: 10px;
        }
        .copy-btn:hover {
            background: #45a049;
        }
        .copy-btn:active {
            background: #3d8b40;
        }
        .status {
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            margin-left: 10px;
        }
        .status.success {
            background: #e8f5e9;
            color: #2e7d32;
        }
        .status.failed {
            background: #ffebee;
            color: #c62828;
        }
        .info-box {
            background: #e3f2fd;
            border-left: 4px solid #2196F3;
            padding: 15px;
            margin: 20px 0;
            border-radius: 4px;
        }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
        }
        .filename {
            font-family: monospace;
            background: #f5f5f5;
            padding: 2px 6px;
            border-radius: 3px;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <h1>📸 图片上传预览</h1>
    
    <div class="instructions">
        <h2>🚀 快速上传方法</h2>
        <ol>
            <li><strong>点击下方图片</strong>（图片会在新标签页中打开）</li>
            <li>在新标签页中 <strong>右键图片 -> 复制图像</strong>（或按 Cmd+C）</li>
            <li>切换到腾讯文档，<strong>点击对应的单元格</strong>（如 E1、H1）</li>
            <li>按 <strong>Cmd+V 粘贴</strong>图片到单元格中</li>
            <li>重复以上步骤完成所有图片上传</li>
        </ol>
        
        <div class="info-box">
            💡 <strong>提示：</strong>也可以直接从Finder中拖拽图片到腾讯文档单元格中
        </div>
    </div>
'''
    
    # E列图片
    e_items = [(item['row'], item) for item in results.get('c_column', []) 
               if item['status'] == 'success' and item['screenshot']]
    
    if e_items:
        html_content += '''
    <div class="section">
        <h2>📊 E列图片（C列URL截图）</h2>
        <div class="grid">
'''
        for row, item in e_items:
            image_path = item['screenshot']
            image_name = os.path.basename(image_path)
            url = item['url']
            
            if os.path.exists(image_path):
                # 转换为相对路径
                rel_path = os.path.relpath(image_path, os.path.dirname(output_file))
                
                html_content += f'''
        <div class="image-item">
            <h3>
                <span class="cell-badge">E{row}</span>
                <span>第{row}行</span>
            </h3>
            <div class="url">🔗 {url}</div>
            <div class="filename">📁 {image_name}</div>
            <a href="{rel_path}" target="_blank">
                <img src="{rel_path}" alt="E{row}截图" title="点击在新标签页打开，然后复制">
            </a>
            <button class="copy-btn" onclick="copyImagePath('{image_name}')">📋 复制文件名</button>
        </div>
'''
        
        html_content += '''
        </div>
    </div>
'''
    
    # H列图片
    h_items = [(item['row'], item) for item in results.get('g_column', []) 
               if item['status'] == 'success' and item['screenshot']]
    
    if h_items:
        html_content += '''
    <div class="section">
        <h2>📊 H列图片（G列URL截图）</h2>
        <div class="grid">
'''
        for row, item in h_items:
            image_path = item['screenshot']
            image_name = os.path.basename(image_path)
            url = item['url']
            
            if os.path.exists(image_path):
                rel_path = os.path.relpath(image_path, os.path.dirname(output_file))
                
                html_content += f'''
        <div class="image-item">
            <h3>
                <span class="cell-badge">H{row}</span>
                <span>第{row}行</span>
            </h3>
            <div class="url">🔗 {url}</div>
            <div class="filename">📁 {image_name}</div>
            <a href="{rel_path}" target="_blank">
                <img src="{rel_path}" alt="H{row}截图" title="点击在新标签页打开，然后复制">
            </a>
            <button class="copy-btn" onclick="copyImagePath('{image_name}')">📋 复制文件名</button>
        </div>
'''
        
        html_content += '''
        </div>
    </div>
'''
    
    # JavaScript
    html_content += '''
    <script>
        function copyImagePath(filename) {
            navigator.clipboard.writeText(filename).then(() => {
                alert('文件名已复制: ' + filename);
            });
        }
        
        // 统计信息
        window.onload = function() {
            console.log('图片上传预览页面加载完成');
        };
    </script>
</body>
</html>
'''
    
    # 保存HTML
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✓ HTML预览已生成: {output_file}")
    return output_file

def main():
    print("="*60)
    print("图片上传指南生成工具")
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
    
    print(f"\n使用截图目录: {latest_dir}")
    
    # 读取结果统计
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    e_count = sum(1 for item in results.get('c_column', []) 
                  if item['status'] == 'success')
    h_count = sum(1 for item in results.get('g_column', []) 
                  if item['status'] == 'success')
    
    print(f"\n成功截图数量:")
    print(f"  E列: {e_count} 张")
    print(f"  H列: {h_count} 张")
    print(f"  合计: {e_count + h_count} 张")
    
    # 生成HTML预览
    html_file = os.path.join(latest_dir, '上传预览.html')
    generate_html_preview(results_file, latest_dir, html_file)
    
    print("\n" + "="*60)
    print("✅ 准备完成！")
    print("="*60)
    print("\n📖 使用方法：")
    print("1. 打开生成的HTML文件")
    print("2. 点击图片在新标签页中查看")
    print("3. 右键复制图像")
    print("4. 在腾讯文档中粘贴到对应单元格")
    print("\n或者：")
    print("1. 在Finder中打开截图文件夹")
    print("2. 直接拖拽图片到腾讯文档单元格")
    
    # 打开HTML
    print("\n" + "="*60)
    response = input("是否在浏览器中打开预览页面? (y/n): ")
    if response.lower() == 'y':
        os.system(f'open "{html_file}"')
        print("✓ 已在浏览器中打开")
    
    # 打开文件夹
    response = input("是否在Finder中打开截图文件夹? (y/n): ")
    if response.lower() == 'y':
        os.system(f'open "{latest_dir}"')
        print("✓ 已在Finder中打开")
    
    print("\n💡 提示: 也可以随时运行以下命令打开预览:")
    print(f"   open \"{html_file}\"")

if __name__ == '__main__':
    main()
