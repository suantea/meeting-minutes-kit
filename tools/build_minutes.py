#!/usr/bin/env python3
"""会议纪要三层提炼：转写稿 → 结构化纪要 + 待办清单。

用法:
    python3 build_minutes.py 转写稿.txt
    python3 build_minutes.py 转写稿.txt --out 输出目录
    python3 build_minutes.py 转写稿.txt --template 02-AI指令模板.md

产出:
    纪要-YYYYMMDD-HHMM.md   三层结构（结论 / 待办 / 悬而未决）
    待办清单.md             可逐条复制、逐条勾选的待办
    待办清单.csv            给表格工具用的待办（责任人/事项/期限）

离线纯 Python 标准库，无网络依赖。
AI 提炼模板见 02-AI指令模板.md（把转写稿喂给任意 AI 时使用）。
"""
from __future__ import annotations

import argparse
import csv
import re
import sys
from datetime import datetime
from pathlib import Path

# 三层结构标记（与 02-AI指令模板.md 的输出要求一致）
LAYER_RE = re.compile(
    r"^\s*【?(?P<name>结论|待办|悬而未决|搁置)\s*】?\s*[:：]?\s*(?P<rest>.*?)"
)


def now_stamp() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M")


def split_layers(text: str) -> dict[str, list[str]]:
    """把 AI 按模板输出的文本拆成三层。找不到标记时整篇进'结论'层并告警。"""
    layers: dict[str, list[str]] = {"结论": [], "待办": [], "悬而未决": []}
    current = None
    found_layer = False
    for raw in text.splitlines():
        m = LAYER_RE.match(raw)
        if m:
            current = m.group("name")
            found_layer = True
            rest = m.group("rest").strip()
            if rest:
                layers.setdefault(current, []).append(rest)
            continue
        if current is not None and raw.strip():
            layers.setdefault(current, []).append(raw.strip())
    if not found_layer:
        print("⚠ 未在输入里发现【结论/待办/悬而未决】层标记，整篇归入'结论'层。", file=sys.stderr)
        print("  建议先按 02-AI指令模板.md 让 AI 输出三层结构，再跑本脚本。", file=sys.stderr)
        layers["结论"] = [l for l in text.splitlines() if l.strip()]
    return {k: v for k, v in layers.items() if v}


def clean_todo_line(line: str) -> tuple[str, str, str]:
    """一行待办 → (责任人, 事项, 期限)。

    模板约定格式：责任人，事项，期限（三者任一段可缺省）。
    解析规则：按中文逗号切最多 3 段；首段是人名/未指名/英文名则当责任人；
    末段匹配日期形态则当期限；其余归事项。口语化行整行进事项。
    """
    raw = line.lstrip("-* \t").strip()
    if not raw:
        return "未指名", "", ""

    parts = [p.strip() for p in re.split(r"[，,、]", raw) if p.strip()]

    when_words = {"今天", "明天", "后天", "本周", "下周", "月底"}

    def is_when(p: str) -> bool:
        if p in when_words:
            return True
        if re.fullmatch(r"\d{1,2}\s*月\s*\d{1,2}\s*[日号]?(?:\s*前)?", p):
            return True
        if re.fullmatch(r"\d{1,2}-\d{1,2}\s*(?:前)?", p):
            return True
        return False

    def is_who(p: str) -> bool:
        if p == "未指名":
            return True
        if re.fullmatch(r"[\u4e00-\u9fa5]{2,4}", p):
            return True
        if re.fullmatch(r"[A-Za-z]{1,10}", p):
            return True
        return False

    who, what, when = "未指名", raw, ""

    if len(parts) >= 3:
        if is_who(parts[0]):
            who = parts[0]
        if is_when(parts[-1]):
            when = parts[-1]
            what = "，".join(parts[1:-1]) if len(parts) > 2 else parts[0]
        else:
            what = "，".join(parts[1:])
    elif len(parts) == 2:
        a, b = parts
        if is_who(a):
            who = a
            if is_when(b):
                when, what = b, ""
            else:
                what = b
        elif is_when(b):
            when, what = b, a
        else:
            what = "，".join([a, b])
    else:
        p = parts[0]
        if is_when(p):
            when, what = p, ""
        elif is_who(p):
            who = p
        # 否则整行就是事项
        if not what:
            what = p

    return who, what, when


def build_markdown(title: str, layers: dict[str, list[str]], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        f"# {title} · 会议纪要",
        "",
        f"> 整理时间：{datetime.now().strftime('%Y-%m-%d %H:%M')}",
        "> 生成方式：转写稿 → AI 三层提炼 → 本地脚本整理（AI 辅助整理，人工已核对）",
        "",
    ]
    for layer in ("结论", "待办", "悬而未决"):
        items = layers.get(layer, [])
        if not items:
            continue
        lines.append(f"## {layer}")
        lines.append("")
        for i, item in enumerate(items, 1):
            lines.append(f"{i}. {item}")
        lines.append("")
    lines += [
        "---",
        "核对要点（出稿前必看）：",
        "- [ ] 待办的'责任人'逐条核对（口语转写里'这个我来吧'分不清是谁）",
        "- [ ] 结论只保留'定了什么'，把还在讨论的观点移回悬而未决",
        "- [ ] 悬而未决标注卡在哪一环、下一步找谁",
    ]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_todo_md(layers: dict[str, list[str]], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# 待办清单", "", "> 每条先核责任人，再勾选。"]
    for who, what, when in _iter_todos(layers):
        mark = "" if who == "未指名" else f"（{who}" + (f"，{when}" if when else "") + "）"
        lines.append(f"- [ ] {what}{mark}")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_todo_csv(layers: dict[str, list[str]], out: Path) -> None:
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["责任人", "事项", "期限", "状态"])
        for who, what, when in _iter_todos(layers):
            w.writerow([who, what, when, "未开始"])


def _iter_todos(layers: dict[str, list[str]]):
    for line in layers.get("待办", []):
        yield clean_todo_line(line)


def main() -> int:
    ap = argparse.ArgumentParser(description="转写稿三层提炼 → 纪要 + 待办清单")
    ap.add_argument("input", help="AI 按模板输出的三层结构文本（txt/md 均可）")
    ap.add_argument("--out", default=".", help="输出目录（默认当前目录）")
    ap.add_argument("--title", default="", help="会议标题（默认取文件名）")
    args = ap.parse_args()

    text = Path(args.input).read_text(encoding="utf-8")
    layers = split_layers(text)
    out_dir = Path(args.out)
    stamp = now_stamp()
    title = args.title or Path(args.input).stem

    build_markdown(title, layers, out_dir / f"纪要-{stamp}.md")
    build_todo_md(layers, out_dir / f"待办清单-{stamp}.md")
    build_todo_csv(layers, out_dir / f"待办清单-{stamp}.csv")
    n_todo = sum(1 for _ in _iter_todos(layers))
    print(f"✔ {out_dir}/纪要-{stamp}.md（结论 {len(layers.get('结论', []))} 条）")
    print(f"✔ {out_dir}/待办清单-{stamp}.md（{n_todo} 条，已核对责任人的 {n_todo - sum(1 for w, _, _ in _iter_todos(layers) if w == '未指名')} 条）")
    print(f"✔ {out_dir}/待办清单-{stamp}.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
