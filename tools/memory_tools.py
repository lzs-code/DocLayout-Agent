import os
import json

# JSON 文件持久化路径（相对于项目根目录）
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DATA_DIR = os.path.join(_BASE_DIR, "data")
_FILE_PATH = os.path.join(_DATA_DIR, "formatting_preferences.json")


def _ensure_file() -> None:
    """确保 data 目录和 JSON 文件存在（内部辅助函数）"""
    os.makedirs(_DATA_DIR, exist_ok=True)
    if not os.path.exists(_FILE_PATH):
        with open(_FILE_PATH, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False)


def _load_preferences() -> list:
    """从 JSON 文件加载所有偏好记录"""
    _ensure_file()
    with open(_FILE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_preferences(preferences: list) -> None:
    """将所有偏好记录写入 JSON 文件"""
    _ensure_file()
    with open(_FILE_PATH, "w", encoding="utf-8") as f:
        json.dump(preferences, f, ensure_ascii=False, indent=2)


def save_formatting_preference(preference_type: str, description: str) -> str:
    """
    将一条排版偏好追加保存到本地 JSON 文件。

    参数:
        preference_type: 偏好类型，如 "标题字体"、"正文缩进"、"行距设置" 等
        description: 偏好描述，如 "一级标题使用黑体三号加粗居中"

    返回:
        保存结果字符串。
    """
    preferences = _load_preferences()

    record = {
        "preference_type": preference_type,
        "description": description,
    }
    preferences.append(record)
    _save_preferences(preferences)

    return f"已保存偏好 [{preference_type}]：{description}"


def search_formatting_preference(query: str) -> str:
    """
    在已存储的偏好中通过关键词匹配搜索，返回第一条匹配的偏好描述。

    匹配规则：
    - 如果 query 中包含某条偏好的 preference_type，视为匹配
    - 如果某条偏好的 description 中包含 query 的任意关键词，视为匹配

    参数:
        query: 查询文本，如 "标题应该用什么字体"

    返回:
        匹配到的第一条偏好的 description；没有匹配时返回空字符串。
    """
    preferences = _load_preferences()

    if not preferences:
        return ""

    keywords = query.strip().split()

    for record in preferences:
        pref_type = record.get("preference_type", "")
        desc = record.get("description", "")

        # 规则 1：query 包含 preference_type
        if pref_type and pref_type in query:
            return desc

        # 规则 2：description 包含 query 中的任意关键词
        for kw in keywords:
            if kw in desc:
                return desc

    return ""
