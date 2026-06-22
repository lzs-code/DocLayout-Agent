import os
import requests
import json
from dotenv import load_dotenv
import pathlib
from tools.docx_tools import analyze_docx, modify_docx

# 加载 .env
env_path = pathlib.Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

# ========== 1. 定义工具 ==========
def calculator(expression: str) -> str:
    """计算一个数学表达式，返回结果字符串"""
    try:
        result = eval(expression)
        return f"计算结果: {result}"
    except Exception as e:
        return f"计算出错: {e}"

# 工具清单（Agent 可用）
TOOLS = {
    "analyze_docx": {
        "function": analyze_docx,
        "description": "分析Word文档的格式。输入参数（字符串）：docx_path（docx文件路径）。返回：所有段落的字体、字号、加粗、对齐、缩进、大纲级别等信息。修改格式前应先调用此工具。"
    },
    "modify_docx": {
        "function": modify_docx,
        "description": "修改指定段落的格式。输入参数（JSON对象）：docx_path（文件路径）、paragraph_index（段落序号，从1开始）、font_name（字体名称，可选）、font_size（字号磅值，可选）、bold（是否加粗True/False，可选）、alignment（对齐方式LEFT/CENTER/RIGHT/JUSTIFY，可选）、first_line_indent（首行缩进如'2字符'或'0.74厘米'，可选）。未指定的参数不要传。"
    }
}

# ========== 2. 组装提示词（告诉 LLM 怎么思考、怎么用工具） ==========
def build_prompt(user_input: str) -> str:
    tool_descriptions = "\n".join([
        f"- {name}: {info['description']}" 
        for name, info in TOOLS.items()
    ])
    
    prompt = f"""你是一个专业的Word排版助手。用户会给你一个排版任务，请自动完成，不要反问用户。

可用工具：
{tool_descriptions}

执行规则：
- 如果任务涉及修改格式，必须先调用 analyze_docx 读取文档的当前格式。
- 分析完格式后，根据用户的要求，逐段调用 modify_docx 进行修改。
- 每次修改只改一个段落，参数只填用户要求改的属性，其他保持 None。
- 全部修改完成后，报告你修改了哪些段落、哪些属性。
- 不要反复确认，直接执行。

输出格式：
- 需要使用工具时，只输出一行 JSON：{{"action": "工具名称", "action_input": 输入参数}}
  输入参数可以是字符串（单参数工具如 analyze_docx）或 JSON 对象（多参数工具如 modify_docx，JSON 对象的 key 必须与工具定义的参数名完全一致）。
- 任务全部完成时，只输出一行 JSON：{{"action": "Final Answer", "action_input": "完成的总结报告"}}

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
    # 尝试解析 JSON，如果失败就当作最终答案
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        return {"action": "Final Answer", "action_input": content}

# ========== 4. 主循环 ==========
def run_agent(user_input: str, max_steps: int = 5):
    """Agent 主循环：思考 -> 行动 -> 观察 -> 重复"""
    step = 0
    while step < max_steps:
        step += 1
        print(f"\n--- 第 {step} 步 ---")
        
        # 1. 构造提示词
        prompt = build_prompt(user_input)
        
        # 2. 调用 LLM，得到决策
        decision = call_llm(prompt)
        action = decision.get("action")
        action_input = decision.get("action_input")
        
        print(f"思考：执行动作 '{action}'，输入 '{action_input}'")
        
        # 3. 执行动作
        if action == "Final Answer":
            print(f"\n✅ 最终答案：{action_input}")
            return action_input
        
        elif action in TOOLS:
            tool_func = TOOLS[action]["function"]
            if isinstance(action_input, dict):
                observation = tool_func(**action_input)
            else:
                observation = tool_func(action_input)
            print(f"观察：{observation}")
            # 将观察结果追加到用户输入中，进入下一轮
            user_input += f"\n\n[工具 {action} 返回结果]：{observation}"
        else:
            observation = f"错误：未找到工具 '{action}'"
            print(f"观察：{observation}")
            user_input += f"\n\n[错误]：{observation}"
    
    print("\n⚠️ 达到最大步数，强制结束。")
    return "无法在指定步数内完成任务。"

# ========== 5. 测试 ==========
if __name__ == "__main__":
    task = input("请输入任务：")
    run_agent(task)