# DocLayout-Agent v2.0

基于 LLM 的智能 Word 文档排版助手。通过自然语言指令自动分析和修改 `.docx` 文件的格式，支持命令行和 Streamlit 网页两种交互方式。

## v2.0 新增功能 🆕

### 🎯 目标型排版
用户无需指定具体参数，只需说「帮我把文档排整齐」或「按学术论文规范排版」，Agent 会自动分析文档结构、查询规范、制定计划并逐项执行。

### 📐 内置排版规范查询
新增 `lookup_formatting_rules` 工具，内置**大连理工学位论文规范**和**通用文档规范**两套标准。Agent 可根据文档类型自动选择对应规范，无需用户手动设置字体、字号等参数。

### 🧠 长期记忆偏好
新增 `save_formatting_preference` / `search_formatting_preference` 工具，基于 JSON 文件存储用户的排版偏好。Agent 在执行新任务前会先查询历史偏好，实现个性化排版风格。

### 🔄 修改后自省修复
每次修改段落后，Agent 会**立即重新分析**该段落验证结果。如发现格式与计划不一致（如段落内 run 有独立样式覆盖），自动深入分析原因并尝试更深层的修改（如清除 run 级别格式），最多重试 3 次。

### 💬 Streamlit 对话界面
Web 界面新增 **Agent 思考过程**面板，实时展示每一步的决策逻辑（调用了什么工具、为什么这样修改），完整执行日志可折叠查看。

---

## 功能演示

> **用户输入**：「帮我把这篇论文按大连理工学位论文规范排版」

Agent 自动完成：
1. 🔍 查询历史偏好 → 发现用户之前偏好黑体标题
2. 📐 查询规范 → 获取 thesis 规范中「一级标题」「正文」等格式要求
3. 📊 分析文档 → 识别出 3 个一级标题、15 个正文段落、2 个空段落
4. 📋 生成计划 → 展示修改计划表（段落序号/当前格式/目标格式/修改原因），等待用户确认
5. ⚙️ 逐段执行 → 每改一段立即验证，发现异常自动修复
6. ✅ 输出报告 → 修改 18 段，成功 18 段，失败 0 段
7. 🧠 保存经验 → 将本次偏好存入记忆库

---

## 核心特性

- **自然语言驱动**：用中文描述排版需求，无需编写脚本
- **四阶段工作流**：理解查询 → 分析计划 → 执行自省 → 记忆进化
- **智能段落分析**：自动识别章节标题（"第X章"、"一、…"、"1.1 …"、摘要/目录等关键词）
- **规范 + 偏好双驱动**：结合内置规范和用户历史偏好，自动确定目标格式
- **自省修复机制**：修改 → 验证 → 不一致则深入修复 → 最多重试 3 次
- **多属性修改**：支持字体、字号、加粗、对齐方式、首行缩进等同步调整
- **双界面支持**：命令行直接运行 + Streamlit 可视化网页
- **长期记忆**：用户偏好持久化存储，跨任务复用

---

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
2. 在文本框中输入排版要求（可以是模糊目标如「排整齐」，也可以是精确指令）
3. 点击「开始排版」
4. 查看 Agent 思考过程和最终结果

### 方式二：命令行

```bash
python my_first_agent.py
```

按提示输入排版任务，Agent 会在终端中逐步展示思考过程和执行结果。

## 项目结构

```
agent_develop/
├── my_first_agent.py       # Agent 核心：LLM 调用、工具调度、四阶段主循环
├── app.py                   # Streamlit 网页界面（含思考过程面板）
├── tools/
│   ├── docx_tools.py        # Word 文档工具函数
│   │   ├── analyze_docx()           # 分析文档格式（段落/字体/缩进/标题识别）
│   │   ├── modify_docx()            # 修改指定段落格式
│   │   └── lookup_formatting_rules() # 查询内置排版规范
│   └── memory_tools.py      # 偏好记忆工具
│       ├── save_formatting_preference()    # 保存用户偏好到 JSON
│       └── search_formatting_preference()  # 搜索历史偏好
├── data/
│   └── formatting_preferences.json  # 用户偏好存储文件
├── requirements.txt         # Python 依赖清单
├── .env                     # API Key 配置（不提交到 Git）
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
- 支持修改：字体名称、字号（磅）、加粗、对齐方式、首行缩进（支持厘米和字符单位）
- 未指定参数保持原样不变
- 对无 run 的段落自动创建空 run

### `lookup_formatting_rules(rule_type, item)`
查询内置排版规范。
- `rule_type="thesis"`：大连理工学位论文规范（论文题目、一/二/三级标题、正文、摘要、参考文献、致谢、页眉、页码等）
- `rule_type="general"`：通用文档规范

### `save_formatting_preference(preference_type, description)`
将用户偏好追加保存到 `data/formatting_preferences.json`。

### `search_formatting_preference(query)`
在历史偏好中通过关键词匹配搜索，返回第一条匹配的偏好描述。

## 当前局限

- **不支持 PDF**：仅支持 `.docx` 格式的文档，无法处理 PDF 文件
- **不支持表格**：目前只能分析和修改正文段落，无法处理 Word 表格内的文本格式
- **不支持页眉页脚**：分析范围限于文档正文段落，不包含页眉、页脚、页码区域

## 技术栈

| 组件 | 技术 |
|------|------|
| 语言 | Python 3.11 |
| LLM API | DeepSeek Chat API |
| 文档处理 | python-docx |
| Web 界面 | Streamlit |
| XML 解析 | lxml |
| 偏好存储 | JSON 文件 |

## 学习心得

> 这个项目让我从一个简单的「调 API + 改格式」脚本开始，逐步理解了 **Agent 的核心不在于多聪明，而在于闭环**。
>
> **规划 → 执行 → 自省** 这个闭环是 Agent 可靠性的基石。v1.0 只会「用户说啥我改啥」，经常改完才发现格式不对。v2.0 加入了「修改后立即验证 → 不一致就深入修复」的自省机制后，成功率大幅提升。
>
> 另一个关键收获是 **规范的数字化**。把大连理工的排版规范硬编码为查询表，再结合用户的长期偏好，让 Agent 从「被动执行者」变成了「主动顾问」—— 用户只需要说「排整齐」，Agent 就知道该查什么规范、参考什么历史偏好、如何制定计划。
>
> 技术上最大的挑战是 **run 级别的样式覆盖**。很多 Word 文档中，段落级别的格式会被 run 级别的独立样式覆盖，导致 `modify_docx` 看起来成功了，实际打开文档却没有任何变化。通过直接操作底层 XML，清除 run 级别的冲突属性，最终解决了这个问题。

## 开源协议

MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
