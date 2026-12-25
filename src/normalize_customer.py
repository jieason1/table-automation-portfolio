"""第 3 周练习骨架：客户名称归一。

任务：补完 build_name_map 和 normalize_customer，让文件末尾自测全部通过。
核心原则：能确定的自动归一，不能确定的返回 None 进待确认清单，绝不猜。
"""


def build_name_map(pairs):
    name_map = {}
    for standard, alias in pairs:
        name_map[standard] = standard
        name_map[alias] = standard
        name_map[alias + "公司"] = standard
    return name_map


def normalize_customer(name, name_map):
    if name is None:
        return None
    text = str(name).strip()
    if text == "":
        return None
    return name_map.get(text)


if __name__ == "__main__":
    pairs = [
        ("华东智造有限公司", "华东智造"),
        ("南方云服科技有限公司", "南方云服"),
        ("燕赵建设集团有限公司", "燕赵建设"),
    ]
    name_map = build_name_map(pairs)
    cases = [
        ("华东智造有限公司", "华东智造有限公司"),
        (" 华东智造有限公司 ", "华东智造有限公司"),
        ("华东智造", "华东智造有限公司"),
        ("华东智造公司", "华东智造有限公司"),
        ("南方云服公司", "南方云服科技有限公司"),
        ("燕赵建设", "燕赵建设集团有限公司"),
        ("华东智造有限公事", None),
        ("南方云服科技有限公", None),
        ("", None),
        (None, None),
    ]
    for text, expected in cases:
        result = normalize_customer(text, name_map)
        status = "通过" if result == expected else "失败"
        print(f"[{status}] normalize_customer({text!r}) = {result!r}，期望 {expected!r}")
