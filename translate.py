#!/usr/bin/env python3
"""Rally Navigator 中文汉化工具

用法:
  python translate.py <en_json路径> [-o 输出目录]

示例:
  python translate.py "e:\Rally Navigator\resources\locales\en\translation.json"
  python translate.py "en.json" -o "output"
"""

import sys
import os
import argparse
import json
from pathlib import Path
from src.translator import translate_json


def main():
    parser = argparse.ArgumentParser(
        description="Rally Navigator 中文汉化工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python translate.py "e:\\Rally Navigator\\resources\\locales\\en\\translation.json"
  python translate.py input.json -o my_translation
        """
    )
    parser.add_argument(
        "input",
        nargs="?",
        default=r"e:\Rally Navigator\resources\locales\en\translation.json",
        help="英文翻译文件路径 (default: Rally Navigator en/translation.json)"
    )
    parser.add_argument(
        "-o", "--output",
        default=os.path.join("resources", "locales", "zh-Hans-CN"),
        help="输出目录 (default: resources/locales/zh-Hans-CN)"
    )
    output_group = parser.add_mutually_exclusive_group()
    output_group.add_argument(
        "-s", "--stats",
        action="store_true",
        default=True,
        help="显示翻译统计信息（默认）"
    )
    output_group.add_argument(
        "-q", "--quiet",
        action="store_false",
        dest="stats",
        help="成功时不输出统计信息；错误仍输出到标准错误"
    )

    parser.add_argument("--untranslated-report", type=Path, metavar="FILE",
                        help="将词典未覆盖的原始条目按输入顺序保存为 JSON")
    args = parser.parse_args()

    try:
        report = args.untranslated_report
        if report is not None:
            for protected in (Path(args.input), Path(args.output) / "translation.json"):
                if (report.resolve() == protected.resolve() or
                        (report.exists() and protected.exists() and report.samefile(protected))):
                    raise ValueError("缺译清单不能覆盖输入或翻译输出")
            report.parent.mkdir(parents=True, exist_ok=True)
        result = translate_json(args.input, args.output)
        if report is not None:
            report.write_text(json.dumps(result["untranslated"], ensure_ascii=False,
                                         indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError) as error:
        print(f"[错误] 无法生成翻译：{error}", file=sys.stderr)
        return 1

    # 输出统计
    if args.stats:
        total = result["total"]
        translated = result["translated"]
        kept = result["kept"]
        print(f"\n{'='*40}")
        print(f"  汉化完成！")
        print(f"{'='*40}")
        print(f"  总条目数:     {total}")
        print(f"  已翻译:       {translated:>4} ({translated * 100 // total if total else 0}%)")
        print(f"  保留原文:     {kept:>4} ({kept * 100 // total if total else 0}%)")
        print(f"  输出文件:     {result['output']}")
        print(f"{'='*40}")

        if result["untranslated"]:
            print(f"\n  未翻译条目 (前20条):")
            for item in result["untranslated"][:20]:
                print(f"    - {item['id']}")
            if len(result["untranslated"]) > 20:
                print(f"    ... 还有 {len(result['untranslated'])-20} 条")

        print("\n✅ 完成！")
    return 0


if __name__ == "__main__":
    # Console encoding must not turn a successful translation into a failed run.
    sys.stdout.reconfigure(errors="backslashreplace")
    sys.stderr.reconfigure(errors="backslashreplace")
    sys.exit(main())

