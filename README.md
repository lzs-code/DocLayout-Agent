# DocLayout-Agent

基于 LLM 的智能 Word 文档排版助手。通过自然语言指令自动分析和修改 `.docx` 文件的格式，支持命令行和 Streamlit 网页两种交互方式。

## 功能演示

> **用户输入**：「将正文段落改为宋体小四号，首行缩进 2 字符；一级标题改为黑体三号加粗居中」

Agent 自动完成：
1. 调用 `analyze_docx` 读取文档全部段落的字体、字号、加粗、对齐、缩进、大纲级别
2. 逐段识别章节标题，判断哪些是正文、哪些是标题
3. 依次调用 `modify_docx` 修改每一段的格式
4. 输出修改汇总报告

## 核心特性

- **自然语言驱动**：用中文描述排版需求，无需编写脚本
- **智能段落分析**：自动识别章节标题（"第X章"、"一、…"、"1.1 …"、摘要/目录等关键词）
- **多属性修改**：支持字体、字号、加粗、对齐方式、首行缩进等同步调整
- **双界面支持**：命令行直接运行 + Streamlit 可视化网页
- **格式报告**：生成包含字体、字号、对齐、行距、缩进、大纲级别的完整分析报告

## 环境要求

- Python 3.11+
- DeepSeek API Key（[获取地址](https://platform.deepseek.com/)）

## 安装步骤

```bash
# 1. 克隆项目
git clone <your-repo-url>
cd agent_develop

# 2. 创建虚拟环境（推荐）
python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 配置 API Key
# 编辑 .env 文件，填入你的 DeepSeek API Key
# DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxx
```

## 使用方法

### 方式一：Streamlit 网页界面

```bash
streamlit run app.py
```

浏览器打开后：
1. 上传 `.docx` 文件
2. 在文本框中输入排版要求
3. 点击「开始排版」
4. 查看执行过程和最终结果

### 方式二：命令行

```bash
python my_first_agent.py
```

按提示输入排版任务，Agent 会在终端中逐步展示思考过程和执行结果。

## 项目结构

```
agent_develop/
├── my_first_agent.py      # Agent 核心：LLM 调用、工具调度、主循环
├── app.py                  # Streamlit 网页界面
├── tools/
│   └── docx_tools.py       # Word 文档工具函数
│       ├── analyze_docx()  # 分析文档格式（段落/字体/缩进/标题识别）
│       └── modify_docx()   # 修改指定段落格式
├── requirements.txt        # Python 依赖清单
├── .env                    # API Key 配置（不提交到 Git）
├── .gitignore
└── README.md
```

## 工具函数说明

### `analyze_docx(docx_path, skip_empty=True)`

分析 Word 文档的全部段落格式，返回结构化报告。

- 自动识别候选标题（章节号、中文数字标题、关键词等）
- 显示每个段落的所在章节
- 支持跳过空段落
- 提取字体、字号、加粗、对齐、行距、缩进、大纲级别

### `modify_docx(docx_path, paragraph_index, ...)`

修改指定段落的格式属性。

- 支持修改：字体名称、字号（磅）、加粗、对齐方式（LEFT/CENTER/RIGHT/JUSTIFY）、首行缩进（支持厘米和字符单位）
- 未指定参数保持原样不变

## 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.11 |
| LLM API | DeepSeek Chat API |
| 文档处理 | python-docx |
| Web 界面 | Streamlit |
| XML 解析 | lxml |

## 开源协议

MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
