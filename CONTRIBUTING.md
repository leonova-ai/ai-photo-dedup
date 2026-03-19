# 贡献指南

感谢您对 AI Photo Deduplicator 项目的关注！

## 如何贡献

1. Fork 本仓库
2. 创建您的功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交您的更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 打开一个 Pull Request

## 开发环境设置

```bash
# 克隆仓库
git clone https://github.com/leonova-ai/ai-photo-dedup.git
cd ai-photo-dedup

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或 venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 运行测试
python -m pytest tests/
```

## 代码规范

- 遵循 PEP 8 规范
- 添加适当的注释和文档字符串
- 确保代码通过 flake8 检查

## 报告问题

如果您发现了 bug 或有新功能建议，请通过 GitHub Issues 提交。
