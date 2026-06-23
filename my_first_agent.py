import os
import requests
import json
from dotenv import load_dotenv
import pathlib
from tools.docx_tools import analyze_docx, modify_docx, lookup_formatting_rules
from tools.memory_tools import save_formatting_preference, search_formatting_preference

# 加载 .env
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# ========== 1. 定义工具 ==========
TOOLS = {
    "analyze_docx": {
        "function": analyze_docx,
        "description": "分析Word文档的格式。输入参数（字符串）：docx_path（docx文件路径）。返回：所有段落的字体、字号、加粗、对齐、缩进、大纲级别、候选标题、所在章节等信息。"
    },
    "modify_docx": {
        "function": modify_docx,
        "description": "修改指定段落的格式。输入参数（JSON对象）：docx_path（文件路径）、paragraph_index（段落序号，从1开始）、font_name（字体名称，可选）、font_size（字号磅值，可选）、bold（是否加粗True/False，可选）、alignment（对齐方式LEFT/CENTER/RIGHT/JUSTIFY，可选）、first_line_indent（首行缩进如'2字符'或'0.74厘米'，可选）。未指定的参数不要传。"
    },
    "lookup_formatting_rules": {
        "function": lookup_formatting_rules,
        "description": "查询排版格式规范。输入参数（JSON对象）：rule_type（规范类型，可选'thesis'大连理工学位论文规范或'general'通用规范）、item（格式项目名称，如'一级标题'、'正文'、'摘要标题'等）。返回：该项目的格式规则文本，如'黑体, 三号, 加粗, 居中'。"
    },
    "save_formatting_preference": {
        "function": save_formatting_preference,
        "description": "保存用户的排版偏好到本地记忆库。输入参数（JSON对象）：preference_type（偏好类型，如'标题字体偏好'）、description（偏好描述，如'用户喜欢一级标题用黑体三号加粗居中'）。任务成功完成后调用此工具保存经验。"
    },
    "search_formatting_preference": {
        "function": search_formatting_preference,
        "description": "搜索用户的历史排版偏好。输入参数（字符串）：query（查询文本，如'标题字体'）。返回：匹配到的历史偏好描述，无匹配时返回空字符串。"
    },
}

# ========== 2. 组装提示词 ==========
def build_prompt(user_input: str) -> str:
    tool_descriptions = "\n".join([
        f"- {name}: {info['description']}"
        for name, info in TOOLS.items()
    ])

    prompt = f"""你是一个专业的Word排版顾问。你必须严格遵循以下四阶段工作流来完成用户的排版任务。

## 可用工具
{tool_descriptions}

## 工作流（必须严格按阶段执行，不得跳过或合并）

### 阶段一：理解与查询
1. 调用 search_formatting_preference，用用户指令中的关键词（如"标题"、"正文"、"缩进"等）查询用户的历史排版偏好。
2. 根据用户指令中提到的文档类型（如"论文"、"报告"、"通用文档"），调用 lookup_formatting_rules 查询对应的格式规范：
   - 如果是学位论文 → rule_type="thesis"
   - 如果是普通文档 → rule_type="general"
   - 查询时覆盖指令中涉及的所有项目（如"一级标题"、"二级标题"、"正文"等）。

### 阶段二：分析与计划
1. 调用 analyze_docx 分析目标文档的全部段落格式。
2. 结合查询到的规范、历史偏好和文档当前格式，生成一份详细的«排版修改计划»。
   计划中每一行必须包含以下五列：
   - 段落序号
   - 段落文本（前15字）
   - 当前格式（简述字体/字号/加粗/对齐/缩进）
   - 建议修改为
   - 修改原因（引用哪条规范或偏好）
3. 将计划以 Final Answer 的形式展示给用户，并在末尾明确询问："**以上是排版修改计划，请确认是否执行？回复"行"或"可以"开始执行。**"
4. **绝对禁止在用户确认之前执行任何修改操作。**

### 阶段三：执行与自省
用户确认后，逐条执行计划中的修改项。对每一项必须严格遵守以下循环：
1. 调用 modify_docx 修改当前段落。
2. **立刻**调用 analyze_docx 重新分析该段落，检查修改后的格式是否与计划一致。
3. 对比结果：
   - 如果格式正确 → 输出"段落 N 修改成功"，继续下一条。
   - 如果格式不正确 → 分析失败原因（如段落内部 run 有独立样式、字符样式覆盖段落样式等），尝试更深入的修改方法（如清除 run 级别的格式后重新设置），然后回到步骤1重新修改并再次检查，直到成功为止。最多重试3次，超过3次则记录失败原因并继续下一条。
4. 全部修改完成后，生成一份简洁的修改报告，列出：修改了几个段落、成功几项、失败几项及失败原因。

### 阶段四：记忆与进化
任务全部完成后，总结本次任务的关键信息，调用 save_formatting_preference 保存经验：
- preference_type：根据任务类型命名，如"学位论文标题格式"、"通用正文格式"
- description：简洁描述用户的需求和最终采用的方案，如"用户要求理工类学位论文排版：一级标题黑体三号加粗居中，正文宋体小四两端对齐首行缩进2字符"

## 关键约束
- 禁止跳过任何阶段。
- 阶段二中禁止在用户确认前执行 modify_docx。
- 阶段三中每次修改后必须立即调用 analyze_docx 验证。
- 每次只输出一行 JSON：{{"action": "工具名称", "action_input": 参数}} 或 {{"action": "Final Answer", "action_input": "文本内容"}}。
- 单参数工具（analyze_docx、search_formatting_preference）的 action_input 是字符串。
- 多参数工具（modify_docx、lookup_formatting_rules、save_formatting_preference）的 action_input 是 JSON 对象，key 必须与工具定义的参数名完全一致。
- 不要输出任何 JSON 以外的内容。

用户任务：{user_input}
"""
    return prompt


# ========== 3. 调用 DeepSeek API ==========
def call_llm(prompt: str) -> dict:
    """将提示词发给 DeepSeek，返回解析后的 JSON"""
    headers = {
        "Authorization": f"Bearer {DEEPSEEK_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": prompt}]
    }
    resp = requests.post(
        "https://api.deepseek.com/v1/chat/completions",
        headers=headers,
        json=data
    )
    if resp.status_code != 200:
        return {"action": "Final Answer", "action_input": f"调用 LLM 失败: {resp.text}"}

    content = resp.json()["choices"][0]["message"]["content"]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"action": "Final Answer", "action_input": content}


# ========== 4. 主循环 ==========
def run_agent(user_input: str, max_steps: int = 50, thinking_log: list | None = None):
    """Agent 主循环：思考 -> 行动 -> 观察 -> 重复

    参数:
        user_input: 用户的任务描述
        max_steps: 最大执行步数
        thinking_log: 可选列表，用于收集 Agent 的思考过程（非工具结果），
                      供 Streamlit 等界面展示。
    """
    if thinking_log is None:
        thinking_log = []

    step = 0
    while step < max_steps:
        step += 1
        step_header = f"--- 第 {step} 步 ---"
        print(f"\n{step_header}")

        # 1. 构造提示词
        prompt = build_prompt(user_input)

        # 2. 调用 LLM，得到决策
        decision = call_llm(prompt)
        action = decision.get("action")
        action_input = decision.get("action_input")

        thinking_msg = f"动作：{action} | 输入：{str(action_input)[:200]}"
        print(f"思考：{thinking_msg}")
        thinking_log.append(f"第 {step} 步 → {thinking_msg}")

        # 3. 执行动作
        if action == "Final Answer":
            final_msg = f"✅ 最终答案：\n{action_input}"
            print(f"\n{final_msg}")
            thinking_log.append(final_msg)
            return action_input, thinking_log

        elif action in TOOLS:
            tool_func = TOOLS[action]["function"]
            if isinstance(action_input, dict):
                observation = tool_func(**action_input)
            else:
                observation = tool_func(action_input)
            print(f"观察：{str(observation)[:300]}")
            # 将观察结果追加到用户输入中，进入下一轮
            user_input += f"\n\n[工具 {action} 返回结果]：{observation}"
        else:
            observation = f"错误：未找到工具 '{action}'"
            print(f"观察：{observation}")
            user_input += f"\n\n[错误]：{observation}"

    fail_msg = "⚠️ 达到最大步数，强制结束。"
    print(f"\n{fail_msg}")
    thinking_log.append(fail_msg)
    return "无法在指定步数内完成任务。", thinking_log


# ========== 5. 测试 ==========
if __name__ == "__main__":
    task = input("请输入任务：")
    result, _ = run_agent(task)
    print(f"\n最终结果：{result}")
