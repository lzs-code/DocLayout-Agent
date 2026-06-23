from tools.memory_tools import save_formatting_preference, search_formatting_preference
save_formatting_preference("正文", "正文使用仿宋小四")
print(search_formatting_preference("正文字体"))