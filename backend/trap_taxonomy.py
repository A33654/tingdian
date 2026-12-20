from __future__ import annotations


CANONICAL_TRAPS = [
    "原词陷阱",
    "无中生有",
    "因果倒置",
    "范围扩大",
    "数字偷换",
    "行动错位",
]


TRAP_MAPPING = {
    "原词陷阱": "原词陷阱",
    "原词拼凑": "原词陷阱",
    "原词干扰": "原词陷阱",
    "功能嫁接": "原词陷阱",
    "局部信息代替主旨": "原词陷阱",
    "无中生有": "无中生有",
    "答非所问": "无中生有",
    "并列信息遗漏": "无中生有",
    "双方建议混淆": "无中生有",
    "因果倒置": "因果倒置",
    "因果偷换": "因果倒置",
    "目的偷换": "因果倒置",
    "条件混淆": "因果倒置",
    "转折忽略": "因果倒置",
    "范围扩大": "范围扩大",
    "范围缩小": "范围扩大",
    "功能夸大": "范围扩大",
    "程度扩大": "范围扩大",
    "数字偷换": "数字偷换",
    "时间偷换": "数字偷换",
    "时间范围偷换": "数字偷换",
    "时态偷换": "数字偷换",
    "费用陷阱": "数字偷换",
    "行动错位": "行动错位",
    "观点归属错位": "行动错位",
    "建议主体偷换": "行动错位",
    "方法偷换": "行动错位",
    "身份嫁接": "行动错位",
    # Extra likely model phrasings.
    "原词误导": "原词陷阱",
    "答非所问型": "无中生有",
    "因果倒置型": "因果倒置",
    "范围偷换": "范围扩大",
    "数字陷阱": "数字偷换",
    "主体错位": "行动错位",
}


def normalize_trap_label(label: str) -> str | None:
    value = str(label or "").strip()
    if not value:
        return None
    return TRAP_MAPPING.get(value)


def normalize_traps(labels: list[str] | tuple[str, ...] | None) -> list[str]:
    normalized: list[str] = []
    for label in labels or []:
        canonical = normalize_trap_label(label)
        if canonical and canonical not in normalized:
            normalized.append(canonical)
    return normalized


def unknown_traps(labels: list[str] | tuple[str, ...] | None) -> list[str]:
    unknown: list[str] = []
    for label in labels or []:
        if str(label or "").strip() and normalize_trap_label(label) is None and label not in unknown:
            unknown.append(label)
    return unknown
