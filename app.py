import streamlit as st
import os
import io
import contextlib
from my_first_agent import run_agent

st.set_page_config(page_title="Word排版助手", layout="wide")

st.title("📄 Word 排版助手")
st.caption("上传文档 → 输入要求 → 一键排版")

# ========== 左侧：输入区 ==========
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("📎 上传文档")
    uploaded_file = st.file_uploader("选择 .docx 文件", type=["docx"])

    st.subheader("✍️ 排版要求")
    requirements = st.text_area(
        "描述你想要的排版效果",
        placeholder="例如：\n1. 所有正文段落改为宋体小四号，首行缩进2字符\n2. 一级标题改为黑体三号加粗居中\n3. 二级标题改为黑体四号加粗左对齐",
        height=200,
    )

    start_btn = st.button("开始排版", type="primary", use_container_width=True)

# ========== 右侧：结果区 ==========
with col2:
    st.subheader("📋 执行结果")

    if "output_text" not in st.session_state:
        st.session_state.output_text = ""
    if "final_result" not in st.session_state:
        st.session_state.final_result = ""
    if "thinking_log" not in st.session_state:
        st.session_state.thinking_log = []

    if start_btn:
        if not uploaded_file:
            st.error("请先上传 .docx 文件")
        elif not requirements.strip():
            st.error("请输入排版要求")
        else:
            # 保存上传的文件
            save_path = os.path.join(os.getcwd(), uploaded_file.name)
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            st.info(f"文件已保存：{save_path}")

            # 构造任务（将文件路径写入任务描述）
            task = f"文件路径：{save_path}\n排版要求：{requirements}"

            # 运行 Agent 并捕获控制台输出
            output_buffer = io.StringIO()
            thinking_list = []
            with st.spinner("Agent 正在执行排版任务，请稍候..."):
                with contextlib.redirect_stdout(output_buffer):
                    try:
                        result, thinking_list = run_agent(task, thinking_log=thinking_list)
                    except Exception as e:
                        result = f"执行出错：{e}"
                        thinking_list.append(f"执行出错：{e}")

            st.session_state.output_text = output_buffer.getvalue()
            st.session_state.final_result = result
            st.session_state.thinking_log = thinking_list

            # 清理上传的文件
            if os.path.exists(save_path):
                os.remove(save_path)

    # 显示 Agent 的思考过程
    if st.session_state.thinking_log:
        with st.expander("🧠 Agent 的思考过程", expanded=False):
            for line in st.session_state.thinking_log:
                st.text(line)

    # 显示完整执行日志
    if st.session_state.output_text:
        with st.expander("🔍 完整执行日志（点击展开）", expanded=False):
            st.code(st.session_state.output_text, language="text")

    # 显示最终结果
    if st.session_state.final_result:
        st.success(st.session_state.final_result)
