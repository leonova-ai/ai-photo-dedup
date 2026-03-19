# AI 智能清理重复照片

一个基于 AI 的重复照片检测和清理工具。

## 功能特性

- 🤖 使用感知哈希算法检测相似图片
- 🎯 支持多种图片格式 (JPG, PNG, GIF, WebP, HEIC)
- 📊 智能分组展示重复照片
- ⚡ 快速扫描，支持大容量图库
- 🛡️ 安全删除，支持预览和确认
- 🖼️ 保留最佳质量版本

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python photo_dedup.py /path/to/your/photos
```

## 工作原理

1. **特征提取**: 使用感知哈希 (pHash) 提取图片特征
2. **相似度计算**: 计算汉明距离判断图片相似度
3. **智能分组**: 将相似图片分组展示
4. **质量评估**: 自动选择最佳质量版本保留

## 项目结构

```
ai-photo-dedup/
├── photo_dedup.py      # 主程序
├── utils.py            # 工具函数
├── requirements.txt    # 依赖列表
├── README.md          # 项目说明
└── tests/             # 测试文件
```

## License

MIT License
