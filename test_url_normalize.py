#!/usr/bin/env python3
"""
测试URL规范化功能
"""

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

# 测试用例
test_cases = [
    ("https://www.example.com", "https://www.example.com"),
    ("http://www.example.com", "http://www.example.com"),
    ("www.example.com", "https://www.example.com"),
    ("example.com", "https://example.com"),
    ("github.com/user/repo", "https://github.com/user/repo"),
    ("www.baidu.com", "https://www.baidu.com"),
    ("  example.com  ", "https://example.com"),  # 带空格
]

print("="*60)
print("URL规范化测试")
print("="*60)

all_passed = True
for input_url, expected in test_cases:
    result = normalize_url(input_url)
    passed = result == expected
    all_passed = all_passed and passed
    
    status = "✓" if passed else "✗"
    print(f"\n{status} 输入: {repr(input_url)}")
    print(f"  期望: {expected}")
    print(f"  结果: {result}")
    if not passed:
        print(f"  ❌ 失败!")

print("\n" + "="*60)
if all_passed:
    print("✅ 所有测试通过!")
else:
    print("❌ 部分测试失败")
print("="*60)
