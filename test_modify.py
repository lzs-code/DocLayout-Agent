from tools.docx_tools import modify_docx

result = modify_docx(
    docx_path="第八站_喜欢一个人然后呢_终稿v4.docx",   # 替换成你的真实文件名
    paragraph_index=408,
    font_name="黑体",
    font_size=36,
    bold=True,
    alignment="CENTER"
)
print(result)