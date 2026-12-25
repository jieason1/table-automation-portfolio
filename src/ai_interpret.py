"""第 5 周练习：AI 解读提示词生成 + 数字核对。
核心原则：确定性计算归 Python，AI 只做文字表达；清单外数字一律视为编造或笔误。
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"

ALLOWED_NUMBERS = [214, 2186, 37492900, 157, 4800500, 12.80, 11336500, 30.24, 9, 32]


def extract_numbers(text):
    numbers = []
    for match in re.finditer(r"-?\d[\d,]*\.?\d*%?", text):
        raw = match.group().replace(",", "").replace("%", "")
        numbers.append(float(raw))
    return numbers


def check_numbers(text, allowed, tol=0.01):
    bad = []
    for num in extract_numbers(text):
        if not any(abs(num - ok) <= tol for ok in allowed):
            bad.append(num)
    return bad


def build_prompt():
    return """你是一名经营分析助手。请根据下面的事实清单，写一段 300 字以内的报表解读。

事实清单（只能使用这些数字，不许出现清单外的任何数字）：
- 纳入订单 214 行，数量合计 2186，订单金额合计 37,492,900 元
- 纳入回款 157 笔，回款金额合计 4,800,500 元
- 期间回款订单比 12.80%（回款未关联订单号，只能叫期间回款订单比，不许改名叫回款率）
- 华东区域订单金额 11,336,500 元，占 30.24%，为各区域最高
- 异常清单 9 行未纳入报表，等待人工确认
- 负责人为空 32 行，已照常纳入，仅作提醒

约束：
- 不谈增长、趋势、预测（没有上期数据）
- 必须提到异常 9 行和负责人为空 32 行
- 数字写法与清单一致
"""


if __name__ == "__main__":
    cases = [
        ("纳入订单214行，金额37,492,900元，期间回款订单比12.80%，异常9行。", []),
        ("订单金额增长20%，达到37,492,900元。", [20.0]),
        ("回款金额4,800,501元。", [4800501.0]),
    ]
    for text, expected in cases:
        result = check_numbers(text, ALLOWED_NUMBERS)
        status = "通过" if result == expected else "失败"
        print(f"[{status}] check_numbers({text!r}) = {result!r}，期望 {expected!r}")
prompt = build_prompt()
print(prompt)
(OUT / "ai_prompt.txt").write_text(prompt, encoding="utf-8")
text = (OUT / "ai_interpretation.txt").read_text(encoding="utf-8")
bad = check_numbers(text, ALLOWED_NUMBERS)
print("核对结果:", "通过" if not bad else f"不通过，清单外数字: {bad}")