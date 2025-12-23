#!/usr/bin/env python3
"""
使用MCP Chrome DevTools自动上传图片到腾讯文档
这个脚本会生成可以直接在MCP环境中执行的操作指令
"""
import json
import os

def generate_mcp_instructions(results_file, screenshots_dir):
    """生成MCP操作指令"""
    
    with open(results_file, 'r', encoding='utf-8') as f:
        results = json.load(f)
    
    instructions = []
    
    instructions.append({
        'step': 'intro',
        'description': '准备工作',
        'actions': [
            '1. 确保腾讯文档表格已在浏览器中打开',
            '2. 确保已登录并有编辑权限',
            '3. 准备开始上传图片'
        ]
    })
    
    # E列图片（C列URL截图）
    for item in results.get('c_column', []):
        if item['status'] == 'success' and item['screenshot']:
            row = item['row']
            image_path = os.path.abspath(item['screenshot'])
            
            instructions.append({
                'step': f'upload_e_{row}',
                'cell': f'E{row}',
                'image': image_path,
                'description': f'上传C列第{row}行URL的截图到E{row}',
                'url': item['url']
            })
    
    # H列图片（G列URL截图）
    for item in results.get('g_column', []):
        if item['status'] == 'success' and item['screenshot']:
            row = item['row']
            image_path = os.path.abspath(item['screenshot'])
            
            instructions.append({
                'step': f'upload_h_{row}',
                'cell': f'H{row}',
                'image': image_path,
                'description': f'上传G列第{row}行URL的截图到H{row}',
                'url': item['url']
            })
    
    return instructions

def generate_markdown_guide(instructions, output_file='上传指南.md'):
    """生成Markdown格式的上传指南"""
    
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write('# 图片上传指南\n\n')
        f.write('## 方案说明\n\n')
        f.write('由于腾讯文档不支持API上传图片，提供以下两种方案：\n\n')
        
        f.write('### 方案1：手动批量上传（推荐）\n\n')
        f.write('**步骤：**\n\n')
        f.write('1. 打开腾讯文档表格\n')
        f.write('2. 点击要插入图片的单元格\n')
        f.write('3. 右键 -> 插入 -> 图片 -> 从本地上传\n')
        f.write('4. 选择对应的截图文件\n\n')
        
        f.write('### 方案2：复制粘贴（最快）\n\n')
        f.write('**步骤：**\n\n')
        f.write('1. 在Finder中打开截图文件夹\n')
        f.write('2. 双击打开截图（用预览应用）\n')
        f.write('3. Cmd+C 复制图片\n')
        f.write('4. 回到腾讯文档，点击目标单元格\n')
        f.write('5. Cmd+V 粘贴\n\n')
        
        f.write('---\n\n')
        f.write('## 详细上传清单\n\n')
        
        # E列
        e_items = [ins for ins in instructions if ins.get('cell', '').startswith('E')]
        if e_items:
            f.write('### E列（C列URL截图）\n\n')
            f.write('| 单元格 | URL | 截图文件 |\n')
            f.write('|--------|-----|----------|\n')
            for item in e_items:
                cell = item['cell']
                url = item['url'][:50] + '...' if len(item['url']) > 50 else item['url']
                image_name = os.path.basename(item['image'])
                f.write(f'| {cell} | {url} | {image_name} |\n')
            f.write('\n')
        
        # H列
        h_items = [ins for ins in instructions if ins.get('cell', '').startswith('H')]
        if h_items:
            f.write('### H列（G列URL截图）\n\n')
            f.write('| 单元格 | URL | 截图文件 |\n')
            f.write('|--------|-----|----------|\n')
            for item in h_items:
                cell = item['cell']
                url = item['url'][:50] + '...' if len(item['url']) > 50 else item['url']
                image_name = os.path.basename(item['image'])
                f.write(f'| {cell} | {url} | {image_name} |\n')
            f.write('\n')
        
        f.write('---\n\n')
        f.write('## 快捷操作流程\n\n')
        f.write('### E列上传流程\n\n')
        for i, item in enumerate(e_items, 1):
            f.write(f'{i}. 点击单元格 **{item["cell"]}**\n')
            f.write(f'   - 图片: `{os.path.basename(item["image"])}`\n')
            f.write(f'   - Cmd+V 粘贴或右键插入\n\n')
        
        f.write('### H列上传流程\n\n')
        for i, item in enumerate(h_items, 1):
            f.write(f'{i}. 点击单元格 **{item["cell"]}**\n')
            f.write(f'   - 图片: `{os.path.basename(item["image"])}`\n')
            f.write(f'   - Cmd+V 粘贴或右键插入\n\n')
        
        f.write('---\n\n')
        f.write('## 提示\n\n')
        f.write('- 所有截图文件都在当前目录下\n')
        f.write('- 文件名格式: `E列_第N行.png` 或 `H列_第N行.png`\n')
        f.write('- 如果某个URL无法打开，对应的截图不会生成\n')
        f.write('- 建议使用复制粘贴方式（方案2），最快捷\n')
    
    print(f"✓ 上传指南已生成: {output_file}")

def generate_applescript_helper(instructions, screenshots_dir):
    """生成AppleScript辅助脚本（macOS自动化）"""
    
    script_content = '''#!/usr/bin/osascript
# macOS自动化脚本 - 批量复制图片到剪贴板
# 使用方法：运行此脚本，然后在腾讯文档中按Cmd+V粘贴

tell application "Finder"
    set imageFolder to POSIX file "SCREENSHOTS_DIR" as alias
end tell

tell application "System Events"
'''
    
    script_content = script_content.replace('SCREENSHOTS_DIR', screenshots_dir)
    
    for item in instructions:
        if item.get('step') == 'intro':
            continue
        
        image_path = item['image']
        cell = item['cell']
        
        script_content += f'''
    # 复制到 {cell}
    display notification "复制图片到 {cell}" with title "图片上传"
    delay 2
'''
    
    script_content += '''
end tell
'''
    
    script_file = 'upload_helper.scpt'
    with open(script_file, 'w', encoding='utf-8') as f:
        f.write(script_content)
    
    os.chmod(script_file, 0o755)
    print(f"✓ AppleScript辅助脚本已生成: {script_file}")

def main():
    print("="*60)
    print("图片上传准备工具")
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
    
    # 生成指令
    instructions = generate_mcp_instructions(results_file, latest_dir)
    
    # 统计
    total = len([i for i in instructions if i.get('step') != 'intro'])
    e_count = len([i for i in instructions if i.get('cell', '').startswith('E')])
    h_count = len([i for i in instructions if i.get('cell', '').startswith('H')])
    
    print(f"\n需要上传的图片:")
    print(f"  E列: {e_count} 张")
    print(f"  H列: {h_count} 张")
    print(f"  合计: {total} 张")
    
    # 生成上传指南
    guide_file = os.path.join(latest_dir, '上传指南.md')
    generate_markdown_guide(instructions, guide_file)
    
    # 保存指令JSON
    instructions_file = os.path.join(latest_dir, 'upload_instructions.json')
    with open(instructions_file, 'w', encoding='utf-8') as f:
        json.dump(instructions, f, ensure_ascii=False, indent=2)
    print(f"✓ 上传指令已保存: {instructions_file}")
    
    print("\n" + "="*60)
    print("准备完成！")
    print("="*60)
    print(f"\n请查看: {guide_file}")
    print("\n推荐使用方案2（复制粘贴）：")
    print("1. 打开截图文件夹:", latest_dir)
    print("2. 双击打开截图，Cmd+C复制")
    print("3. 在腾讯文档中点击单元格，Cmd+V粘贴")
    print("4. 重复以上步骤完成所有上传")
    
    # 打开截图文件夹
    response = input("\n是否在Finder中打开截图文件夹? (y/n): ")
    if response.lower() == 'y':
        os.system(f'open "{latest_dir}"')
    
    # 打开上传指南
    response = input("是否打开上传指南? (y/n): ")
    if response.lower() == 'y':
        os.system(f'open "{guide_file}"')

if __name__ == '__main__':
    main()
