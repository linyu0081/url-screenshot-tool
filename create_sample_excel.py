#!/usr/bin/env python3
"""
创建示例Excel文件用于测试
"""
import pandas as pd

# 示例数据
data = {
    'url': [
        'https://www.baidu.com',
        'www.google.com',
        'github.com',
        'www.bilibili.com',
        'zhihu.com'
    ],
    '网站名称': [
        '百度',
        '谷歌',
        'GitHub',
        '哔哩哔哩',
        '知乎'
    ],
    '分类': [
        '搜索引擎',
        '搜索引擎',
        '代码托管',
        '视频网站',
        '问答社区'
    ]
}

df = pd.DataFrame(data)
df.to_excel('示例URL列表.xlsx', index=False)

print("✓ 已创建示例文件: 示例URL列表.xlsx")
print("\n文件包含:")
print(f"  - {len(data['url'])} 个URL")
print("  - 列: url, 网站名称, 分类")
print("\n可以直接在Web工具中上传此文件进行测试！")
