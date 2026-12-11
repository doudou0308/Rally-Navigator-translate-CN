"""Rally Navigator 翻译核心模块

负责读取英文 JSON 翻译文件，应用中文字典进行翻译，输出结果。
"""

import json
import os
from pathlib import Path
import stat
import tempfile
from src.trans_map import trans_map


def same_file(first, second):
    first, second = Path(first), Path(second)
    return (first.resolve() == second.resolve() or
            (first.exists() and second.exists() and first.samefile(second)))


def write_json_atomic(path, records, *, trailing_newline=False):
    """Publish a complete JSON file and preserve existing POSIX permission bits."""
    path = Path(path)
    try:
        mode = path.stat().st_mode
    except FileNotFoundError:
        mode = None
    if mode is not None and not stat.S_ISREG(mode):
        raise ValueError(f"输出路径必须是普通文件：{path}")

    temporary = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w", encoding="utf-8", dir=path.parent, prefix=".translation-",
            suffix=".tmp", delete=False
        ) as stream:
            temporary = stream.name
            json.dump(records, stream, ensure_ascii=False, indent=2)
            if trailing_newline:
                stream.write("\n")
        if mode is not None and os.name == "posix":
            os.chmod(temporary, mode & 0o777)
        os.replace(temporary, path)
    finally:
        if temporary is not None and os.path.exists(temporary):
            os.unlink(temporary)


def translate_json(input_path, output_dir):
    """将英文翻译 JSON 文件汉化并输出。

    Args:
        input_path: 英文 translation.json 路径
        output_dir: 输出目录路径

    Returns:
        dict: {
            "total": 总条目数,
            "translated": 已翻译数,
            "kept": 保留原文数,
            "untranslated": 未翻译条目列表,
            "output": 输出文件路径
        }
    """
    output_path = os.path.join(output_dir, "translation.json")
    if same_file(input_path, output_path):
        raise ValueError("翻译输出不能覆盖输入文件，请用 -o 指定其他目录")

    # 读取输入
    with open(input_path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)

    if not isinstance(data, list):
        raise ValueError("翻译文件顶层必须是数组")

    # 执行翻译
    output = []
    untranslated = []

    translated_count = 0
    for index, item in enumerate(data, start=1):
        if not isinstance(item, dict) or "id" not in item or not isinstance(item.get("content"), str):
            raise ValueError(f"第 {index} 条记录必须包含 id 和字符串 content")
        content = item["content"]
        if content in trans_map:
            translated = trans_map[content]
        else:
            translated = content  # 保留原文
            untranslated.append(item)

        if translated != content:
            translated_count += 1

        output.append({**item, "content": translated})

    # 写入输出
    os.makedirs(output_dir, exist_ok=True)
    write_json_atomic(output_path, output)

    return {
        "total": len(data),
        "translated": translated_count,
        "kept": len(data) - translated_count,
        "untranslated": untranslated,
        "output": output_path,
    }

