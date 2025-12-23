# 腾讯文档URL自动截图工具

> 自动化处理腾讯文档Excel表格中的URL截图任务

## 🎯 功能

- ✅ 从C列读取URL，自动截图保存到E列
- ✅ 从G列读取URL，自动截图保存到H列  
- ✅ 自动识别URL格式（支持不带 https:// 的域名）
- ✅ 智能重试机制，自动标记无法打开的链接
- ✅ 生成HTML预览页面，便捷上传图片到表格
- ✅ 详细的处理报告和统计

## 🚀 快速开始

### 1. 安装依赖
```bash
pip3 install -r requirements.txt
```

### 2. 提取URL
```bash
# 从腾讯文档复制C列URL，然后运行：
python3 extract_from_clipboard.py  # 选择选项1

# 从腾讯文档复制G列URL，然后运行：
python3 extract_from_clipboard.py  # 选择选项2
```

### 3. 自动截图
```bash
python3 screenshot_urls.py
```

### 4. 上传图片
```bash
python3 generate_upload_guide.py
# 在浏览器中打开HTML页面，复制粘贴图片到腾讯文档
```

## 📖 详细文档

| 文档 | 说明 |
|------|------|
| [快速开始.md](快速开始.md) | 3步完成任务 |
| [完整使用指南.md](完整使用指南.md) | 详细的使用说明 |
| [图片上传方案.md](图片上传方案.md) | 如何上传截图到表格 |
| [使用示例.md](使用示例.md) | 实际操作示例 |
| [更新说明.md](更新说明.md) | URL自动补全功能 |

## ✨ 主要特性

### 自动URL规范化
无需手动添加 `https://`，支持多种格式：
```
www.baidu.com     → https://www.baidu.com
github.com        → https://github.com
https://google.com → https://google.com (保持不变)
```

### 智能处理
- 自动重试失败的URL（最多2次）
- 超时检测（15秒）
- 详细的错误报告

### HTML预览上传
生成精美的HTML页面：
- 📸 可视化预览所有截图
- 📍 清晰标注每张图对应的单元格
- 🔗 显示原始URL
- 📋 一键复制粘贴

## 📁 输出文件

运行后生成 `screenshots_YYYYMMDD_HHMMSS/` 文件夹：
- `E列_第N行.png` - C列URL的截图
- `H列_第N行.png` - G列URL的截图  
- `report.txt` - 处理报告
- `上传预览.html` - 图片上传预览页面
- `processing_results.json` - 详细结果（JSON）

## 🔍 常见问题

### URL格式问题
**Q**: URL没有 `https://` 怎么办？  
**A**: 脚本会自动补充，直接复制即可！

### 上传图片
**Q**: 如何上传截图到腾讯文档？  
**A**: 运行 `generate_upload_guide.py` 生成HTML预览，然后复制粘贴或拖拽上传。详见 [图片上传方案.md](图片上传方案.md)

### 失败处理
**Q**: 某些URL无法打开怎么办？  
**A**: 查看 `report.txt`，失败的URL会标记 ✗ 并显示错误原因。

## 💡 使用技巧

1. **双屏操作**：左屏HTML预览，右屏腾讯文档，效率翻倍
2. **批量处理**：先打开所有图片，再统一复制粘贴
3. **快捷键**：Cmd+C复制，Cmd+V粘贴，Cmd+Tab切换

## 📊 预计时间

- 提取URL：1分钟
- 截图处理：每个URL约10-15秒
- 上传图片：每张约10-20秒

**10个URL总计约5-8分钟**

## 🛠️ 技术栈

- Python 3
- Selenium（浏览器自动化）
- pyperclip（剪贴板操作）
- Chrome浏览器

## 📝 项目结构

```
testdomain/
├── extract_from_clipboard.py    # URL提取工具
├── screenshot_urls.py            # 自动截图脚本
├── generate_upload_guide.py     # 生成上传预览
├── urls_input.json              # URL配置
├── requirements.txt             # Python依赖
├── 快速开始.md                   # 快速指南
├── 完整使用指南.md               # 详细文档
└── screenshots_*/               # 截图输出目录
    ├── E列_第N行.png
    ├── H列_第N行.png
    ├── report.txt
    └── 上传预览.html
```

## ⚙️ 配置选项

可在脚本中修改：
- 超时时间：`screenshot_urls.py` 中的 `set_page_load_timeout(15)`
- 重试次数：`take_screenshot()` 中的 `max_retries=2`
- 浏览器尺寸：`--window-size=1920,1080`

## 🎉 开始使用

阅读 [快速开始.md](快速开始.md) 立即上手！

---

**提示**：首次使用建议查看 [完整使用指南.md](完整使用指南.md) 了解所有功能。
