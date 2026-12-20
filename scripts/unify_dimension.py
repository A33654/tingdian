"""统一金标维度标准：问'打算/建议做什么'的行动推断题统一标 inference。

用法：
    python scripts/unify_dimension.py          # 预览要改的题
    python scripts/unify_dimension.py --apply  # 真正写入

背景：gold-001（plan to do）已标 inference，但 gold-006/016/020/021/022/029
（suggest / will do / plan to / believe / recommend）仍是预填的 detail。
这些题问的都是'将来要做什么'，属行动推断，标准应统一。
"""

from __future__ import annotations

import argparse
from pathlib import Path

import json


ROOT = Path(__file__).resolve().parent.parent
GOLD = ROOT / "data" / "eval" / "gold_questions.json"

TARGETS = {
    "gold-006",
    "gold-016",
    "gold-020",
    "gold-021",
    "gold-022",
    "gold-029",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="真正写入文件；不带则只预览")
    args = parser.parse_args()

    items = json.loads(GOLD.read_text(encoding="utf-8"))
    changed = []

    for item in items:
        if item.get("id") not in TARGETS:
            continue
        old = item.get("expected_dimension")
        if old == "inference":
            continue
        item["expected_dimension"] = "inference"
        item["expected_dimension_label"] = "推断判断"
        item["annotator_notes"] = "统一标准：问打算/建议做什么=行动推断（与 gold-001 一致）"
        changed.append((item["id"], item["question"]["stem"], old))

    if not changed:
        print("没有需要修改的条目（可能已经改过了）。")
        return

    print(f"将修改 {len(changed)} 条：")
    for gold_id, stem, old in changed:
        print(f"  {gold_id}: {old} → inference | {stem}")

    if args.apply:
        GOLD.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\n已写入 {GOLD}")
        print("下一步：python scripts/eval_model.py --limit 30  看维度一致率变化")
    else:
        print("\n以上只是预览。确认无误后运行：python scripts/unify_dimension.py --apply")


if __name__ == "__main__":
    main()
