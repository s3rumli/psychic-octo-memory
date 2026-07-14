# Web Scraper & AI Summarizer

抓取 [quotes.toscrape.com](https://quotes.toscrape.com) 的名言数据，并用 DeepSeek API 进行 AI 总结，最后导出为 Excel 报告。

## 环境准备

```bash
# 1. 创建虚拟环境（可选但推荐）
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate   # Linux/macOS

# 2. 安装依赖
pip install -r requirements.txt

# 3. 配置 API Key
# 编辑 .env 文件，将 DEEPSEEK_API_KEY 设为你的 DeepSeek API 密钥
```

## 运行顺序

按以下顺序依次执行：

```bash
python database.py      # 初始化数据库（建表）
python spider.py        # 爬取所有页面的名言数据
python summarizer.py    # 调用 DeepSeek API 生成总结
python reporter.py      # 导出 Excel 报告
```

## 输出文件

| 文件 | 说明 |
|------|------|
| `data/quotes.db` | SQLite 数据库，存储所有爬取的名言 |
| `summary.md` | DeepSeek 生成的中文总结 |
| `report.xlsx` | Excel 报告（原始数据 + AI 总结两个 Sheet） |

## 项目文件说明

| 文件 | 功能 |
|------|------|
| `database.py` | SQLite 数据库初始化、写入、读取 |
| `spider.py` | 网页爬虫，支持自动翻页和失败重试 |
| `summarizer.py` | 调用 DeepSeek API 生成总结 |
| `reporter.py` | 导出数据为 Excel 文件 |
| `requirements.txt` | Python 依赖清单 |
| `.env` | API Key 配置文件（已被 gitignore 排除） |