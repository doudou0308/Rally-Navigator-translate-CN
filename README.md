# Rally Navigator 简体中文汉化包 / Simplified Chinese Localization

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](#license)

> **English** | **简体中文**

---

**Rally Navigator** is a professional rally roadbook creation software (Windows/macOS). This project provides a **Simplified Chinese translation** with **1,358 of 1,404 entries translated (96.7%)** in the documented sample.

**Rally Navigator** 是一款专业的拉力赛路书制作软件（Windows/macOS）。本项目为其提供了**简体中文翻译**，记录的样本中已翻译 **1,358 / 1,404 条（96.7%）**。

---

## 近期更新 / Recent updates

- 兼容带 BOM 的 UTF-8 语言文件，并校验翻译统计。 Supports UTF-8 input with a BOM and checks translation statistics. [PR #8](https://github.com/doudou0308/Rally-Navigator-translate-CN/pull/8)
- 生成译文时保护输入文件，导出失败时保留已有缺译清单。部署保留首次原始语言备份。 Translation and deployment preserve source files, an existing missing-string report on failure, and the first language backup. [PR #7](https://github.com/doudou0308/Rally-Navigator-translate-CN/pull/7) · [PR #6](https://github.com/doudou0308/Rally-Navigator-translate-CN/pull/6)
- 保留条目中的扩展字段，支持导出缺译清单。 Extra entry fields are retained, and untranslated strings can be exported. [PR #5](https://github.com/doudou0308/Rally-Navigator-translate-CN/pull/5)

## 成果预览 / Preview

汉化覆盖软件全部核心界面 / Covers all core UI areas:

| Category | Examples |
|----------|---------|
| 菜单 / Menus | 文件、编辑、视图、帮助 / File, Edit, View, Help |
| 拉力术语 / Rally Terms | CAP、航点、路书、行程表、控制点 |
| 地形道路 / Terrain | 沙丘、岩石、涉水、柏油路、碎石 |
| 对话框 / Dialogs | 警告、确认、错误、保存、导出 |
| 设置 / Settings | Preferences, Language, Theme, Map |
| PDF 导出 / PDF Export | 路书 PDF、行程表、安全计划 |

- 总条目 / Total entries: **1,404**
- 已翻译 / Translated: **1,358 (96.7%)**
- 保留原文 / Kept as-is: **46** (1,404 − 1,358)。其中既可能有品牌名等有意保留的条目，也可能有词典未收录的条目。 / Includes both unchanged dictionary entries and missing translations.

---

## 快速开始 / Quick Start

### 前置条件 / Prerequisites

- 已安装 **Rally Navigator** / Installed Rally Navigator
- Python 3.7+

### 第一步：生成中文翻译 / Step 1: Generate translation

```bash
cd Rally-Navigator-translate-CN
# 指定你实际安装目录下的英文语言文件 / Use your actual installation path
python translate.py "C:\Program Files\Rally Navigator\resources\locales\en\translation.json"
```

请将路径换成实际位置；不指定输入路径时，脚本使用作者环境中的默认路径。/ Replace the input with your actual path; without an argument the script uses an environment-specific default.

输入支持带或不带 BOM 的 UTF-8 JSON。生成的 JSON 使用无 BOM 的 UTF-8。 / UTF-8 input accepts an optional BOM. Output uses UTF-8 without a BOM.

默认输出 / Default output: `resources/locales/zh-Hans-CN/translation.json`

在脚本中调用时，可加 `--quiet` 隐藏成功信息，错误仍会输出到标准错误。/ Use `--quiet` in scripts to suppress success output while keeping errors on stderr.

### 第二步：部署到软件 / Step 2: Deploy

从仓库根目录运行部署脚本。默认安装在 `C:\Program Files\Rally Navigator` 时，无需参数；其他位置请传入 `-RallyPath`。无需编辑脚本。 / Run the script from the repository root. Supply the installation directory only if it differs from the default.

```powershell
.\deploy.ps1
# 非默认安装位置 / Custom installation directory
# .\deploy.ps1 -RallyPath 'D:\Apps\Rally Navigator'
```

脚本会保留已有立陶宛语文件的第一份备份，再替换语言文件。重复部署不会覆盖该备份。找不到源文件、目标目录不可用或备份失败时，脚本以非零状态退出。 / The first backup is retained across deployments. A missing input, missing locale directory, or failed backup results in a nonzero exit code.

### 第三步：在软件中启用 / Step 3: Enable in the app

1. 启动 **Rally Navigator** / Launch the app
2. 打开菜单 / Open menu: **System and Menu Language**
3. 选择 / Select: **Lietuviškai** *(Lithuanian — 立陶宛语)*
4. 界面切换为简体中文 / Interface switches to Chinese

> **为什么选择立陶宛语？ / Why Lithuanian?**
>
> The app's language list is hardcoded inside `app.asar`. Adding a new language requires modifying and repacking the asar file, which is fragile. **Replacing an existing minority language** (Lithuanian) is simpler, more stable, and reversible.
>
> 该软件的语言列表硬编码在 `app.asar` 中。修改打包 asar 的方式不稳定。**替换现有小众语言（立陶宛语）** 是最简单、最稳定、可逆的方法。

---

## 项目结构 / Project Structure

```
Rally Navigator translate CN/
├── translate.py              # CLI 入口 / Entry point
├── deploy.ps1                # 一键部署脚本 / One-click deploy
├── src/
│   ├── translator.py         # 翻译核心逻辑 / Core logic
│   └── trans_map.py          # 翻译字典（1418 条） / Dictionary (1418 entries)
├── README.md                 # 双语文档 / Bilingual docs
└── .gitignore
```

---

## 自定义翻译 / Customization

编辑 / Edit `src/trans_map.py`：

```python
trans_map = {
    "Original English Text": "Your Translation",
}
```

然后重新运行 / Then re-run:

```bash
python translate.py
```

之后重新部署 / Then re-deploy (Step 2 above).

---

## 测试 / Tests

在仓库根目录运行 / Run from the repository root:

```bash
python -m unittest discover -s tests -v
```

测试覆盖额外字段保留、翻译统计及写入失败时保留旧文件。生成文件时先写入同目录临时文件，成功后再替换目标文件。/ Tests cover metadata preservation, translation statistics, and preservation of existing output on write failure. Output is written to a temporary file in the same directory before replacement.

---

## 还原方法 / How to Restore

```powershell
Copy-Item "C:\Program Files\Rally Navigator\resources\locales\lt\translation.json.lt.bak" `
         "C:\Program Files\Rally Navigator\resources\locales\lt\translation.json" -Force
```

仅在原立陶宛语文件存在时才会创建备份。恢复成功后可保留备份，方便以后再次还原。 / A backup exists only if there was an original locale file. Keep it after restoring.

---

## 工作原理 / How It Works

```
en/translation.json  ──▶  translate.py  ──▶  zh-Hans-CN/translation.json
      (1,404 entries)       + trans_map            (Chinese translation)
                               (1,418 mappings)

zh-Hans-CN/translation.json  ──▶  Copy to lt/  ──▶  Select "Lietuviškai" in app
```

---

## 常见问题 / FAQ

**Q: 软件更新后失效怎么办？/ Lost after app update?**
A: 软件更新会覆盖 `resources/` 目录，重新执行部署步骤即可。App updates overwrite `resources/`. Just re-deploy.

**Q: 如何补充未翻译的条目？/ How to add missing translations?**
A: 使用上面的输入路径运行 `python translate.py "英文语言文件路径"` 查看列表，将条目加入 `src/trans_map.py` 后重新生成。Run `python translate.py "path/to/en/translation.json"` to see the untranslated list, add entries to `src/trans_map.py`, then regenerate.

**Q: 为什么有些条目保留了英文？/ Why are some entries kept in English?**
A: 品牌名（Rally Navigator, RallySafe, TerraPirata 等）、文件格式（PDF, CSV, GPX, KML 等）和数字条目保持原文。Brand names, file format names, and numeric entries remain in English.

---

## License

MIT

## 导出缺译清单

运行 `python translate.py en.json -o output --untranslated-report missing.json`。清单包含词典未收录的原始条目，顺序与输入一致。翻译输出保留各条目的扩展字段。省略该选项时不生成清单。

若输入文件名为 `translation.json`，请用 `-o` 选择不同的目录。译文和缺译清单各自在完整写入后替换目标文件。若清单导出失败，已生成的译文仍可使用，原有清单保留。
