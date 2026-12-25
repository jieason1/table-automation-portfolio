"""AI 解读：提示词生成 + DeepSeek API 调用 + 数字核对。
核心原则：确定性计算归 Python，AI 只做文字表达；清单外数字一律视为编造或笔误。
运行前设置环境变量 DEEPSEEK_API_KEY；未设置时只生成提示词，不调用 API。
"""
import os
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


def call_deepseek(prompt):
    """调用 DeepSeek API 生成解读；失败时返回 None 并打印原因，不抛异常中断流水线。"""
    import requests

    api_key = os.environ.get("DEEPSEEK_API_KEY")
    if not api_key:
        print("未设置 DEEPSEEK_API_KEY，跳过 API 调用")
        return None
    try:
        resp = requests.post(
            "https://api.deepseek.com/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": "deepseek-chat",
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
            },
            timeout=60,
        )
    except requests.exceptions.RequestException as e:
        print(f"API 调用失败（网络）: {e}")
        return None
    if resp.status_code != 200:
        print(f"API 调用失败，状态码 {resp.status_code}: {resp.text[:200]}")
        return None
    return resp.json()["choices"][0]["message"]["content"]


if __name__ == "__main__":
    prompt = build_prompt()
    (OUT / "ai_prompt.txt").write_text(prompt, encoding="utf-8")
    print("提示词已写入 output/ai_prompt.txt")

    text = call_deepseek(prompt)
    if text is None:
        print("无 API 结果，保留已有 output/ai_interpretation.txt 不覆盖")
        raise SystemExit(0)

    bad = check_numbers(text, ALLOWED_NUMBERS)
    if bad:
        print(f"核对不通过，清单外数字: {bad}，不写入文件")
        print("模型原文:", text)
        raise SystemExit(1)

    (OUT / "ai_interpretation.txt").write_text(text, encoding="utf-8")
    print("核对通过，解读已写入 output/ai_interpretation.txt")
    print(text)
