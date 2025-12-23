#!/usr/bin/env python3
"""
从剪贴板提取URL并格式化为JSON
使用方法：
1. 从腾讯文档中选择C列的所有URL单元格，复制
2. 运行此脚本并按提示操作
"""
import json
import re
import pyperclip

def extract_urls_from_text(text):
    """从文本中提取URL"""
    # 按行分割
    lines = text.strip().split('\n')
    
    # 提取URL
    urls = []
    for line in lines:
        line = line.strip()
        
        # 如果行内容看起来像域名或URL
        if line:
            # 匹配完整URL
            if line.startswith('http://') or line.startswith('https://'):
                urls.append(line)
            # 匹配行中的URL
            elif 'http://' in line or 'https://' in line:
                url_pattern = r'https?://[^\s]+'
                matches = re.findall(url_pattern, line)
                urls.extend(matches)
            # 匹配看起来像域名的内容（不带协议）
            elif '.' in line and len(line) > 3:
                # 简单检查是否为域名格式
                # 例如: example.com, www.example.com
                if re.match(r'^[a-zA-Z0-9][-a-zA-Z0-9.]*\.[a-zA-Z]{2,}', line):
                    # 不自动添加协议，保留原样，在截图时再添加
                    urls.append(line)
    
    return urls

def main():
    print("="*60)
    print("URL提取工具 - 从剪贴板提取")
    print("="*60)
    
    # 读取现有配置
    try:
        with open('urls_input.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
    except:
        config = {'c_column': [], 'g_column': []}
    
    print("\n请选择操作:")
    print("1. 提取C列URL（对应E列截图）")
    print("2. 提取G列URL（对应H列截图）")
    print("3. 查看当前配置")
    print("4. 清空配置")
    
    choice = input("\n请输入选项 (1-4): ").strip()
    
    if choice == '3':
        print("\n当前配置:")
        print(json.dumps(config, ensure_ascii=False, indent=2))
        return
    
    if choice == '4':
        config = {'c_column': [], 'g_column': []}
        with open('urls_input.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        print("配置已清空")
        return
    
    if choice not in ['1', '2']:
        print("无效选项")
        return
    
    print("\n操作步骤:")
    print("1. 在腾讯文档中选择要复制的URL单元格")
    print("2. 按 Cmd+C 复制")
    print("3. 回到这里按回车继续")
    input("\n按回车继续...")
    
    try:
        # 从剪贴板读取
        clipboard_text = pyperclip.paste()
        
        if not clipboard_text:
            print("剪贴板为空，请先复制内容")
            return
        
        print(f"\n读取到的内容预览:")
        print("-"*60)
        print(clipboard_text[:500])
        if len(clipboard_text) > 500:
            print("...")
        print("-"*60)
        
        # 提取URL
        urls = extract_urls_from_text(clipboard_text)
        
        if not urls:
            print("\n未找到URL，请检查复制的内容")
            print("确保复制的是包含URL的单元格")
            return
        
        print(f"\n找到 {len(urls)} 个URL:")
        for i, url in enumerate(urls, 1):
            print(f"  {i}. {url}")
        
        confirm = input(f"\n是否保存这 {len(urls)} 个URL? (y/n): ")
        if confirm.lower() != 'y':
            print("已取消")
            return
        
        # 保存到配置
        if choice == '1':
            config['c_column'] = urls
            print(f"已保存到C列配置（对应E列截图）")
        else:
            config['g_column'] = urls
            print(f"已保存到G列配置（对应H列截图）")
        
        with open('urls_input.json', 'w', encoding='utf-8') as f:
            json.dump(config, f, ensure_ascii=False, indent=2)
        
        print("\n配置已更新到 urls_input.json")
        print("\n当前配置摘要:")
        print(f"  C列: {len(config.get('c_column', []))} 个URL")
        print(f"  G列: {len(config.get('g_column', []))} 个URL")
        
        if config.get('c_column') and config.get('g_column'):
            print("\n提示: 两列URL都已配置，可以运行 screenshot_urls.py 开始处理")
        
    except Exception as e:
        print(f"\n错误: {e}")

if __name__ == '__main__':
    try:
        import pyperclip
    except ImportError:
        print("请先安装 pyperclip: pip3 install pyperclip")
        exit(1)
    
    main()
