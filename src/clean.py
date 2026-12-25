"""第 2 周练习骨架：日期与金额标准化。

任务：补完 parse_money 和 parse_date，让文件末尾自测全部通过。
写法可以借助 AI，但要能讲清每一步在做什么。
"""
import re
from datetime import datetime


def parse_money(value):
    """把金额文本转成以元为单位的 float。
    ...
    """
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None

    multiplier = 1
    if text.endswith("万元"):
        multiplier = 10000
        text = text[:-2]

    text = text.replace("¥", "").replace(",", "").replace("元", "").strip()

    try:
        return float(text) * multiplier
    except ValueError:
        return None


def parse_date(value):
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None

    formats = ["%Y-%m-%d", "%Y/%m/%d", "%Y年%m月%d日", "%d-%m-%Y"]
    for fmt in formats:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return None
if __name__ == "__main__":
    money_cases = [
        ("5.76万元", 57600.0),
        ("520000", 520000.0),
        ("¥64,000", 64000.0),
        (" 8500 ", 8500.0),
        ("999", 999.0),
        ("26,000元", 26000.0),
        ("-12000", -12000.0),
    ]
    date_cases = [
        ("2026年10月13日", "2026-10-13"),
        ("26-10-2026", "2026-10-26"),
        ("2026/12/21", "2026-12-21"),
        ("2026-10-13", "2026-10-13"),
        ("2026-13-40", None),
        ("2026年11月6日", "2026-11-06"),
        ("11-12-2026", "2026-12-11"),
    ]
    for text, expected in money_cases:
        result = parse_money(text)
        status = "通过" if result == expected else "失败"
        print(f"[{status}] parse_money({text!r}) = {result!r}，期望 {expected!r}")
    for text, expected in date_cases:
        result = parse_date(text)
        status = "通过" if result == expected else "失败"
        print(f"[{status}] parse_date({text!r}) = {result!r}，期望 {expected!r}")
