"""生成全虚构的模拟业务数据。固定随机种子，保证每次结果一致。"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(20261220)
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

customers = [
    ("华东智造有限公司", "华东智造", "制造业", "华东", "A"),
    ("南方云服科技有限公司", "南方云服", "信息技术", "华南", "A"),
    ("北方能源集团有限公司", "北方能源", "能源", "华北", "B"),
    ("西南医药股份有限公司", "西南医药", "医药", "西南", "A"),
    ("中原物流有限公司", "中原物流", "物流", "华中", "B"),
    ("东方零售集团有限公司", "东方零售", "零售", "华东", "C"),
    ("西部矿业有限公司", "西部矿业", "矿业", "西北", "B"),
    ("江南电子科技有限公司", "江南电子", "电子", "华东", "A"),
    ("岭南食品有限公司", "岭南食品", "食品", "华南", "C"),
    ("燕赵建设集团有限公司", "燕赵建设", "建筑", "华北", "B"),
    ("巴蜀文旅有限公司", "巴蜀文旅", "文旅", "西南", "C"),
    ("齐鲁化工有限公司", "齐鲁化工", "化工", "华东", "B"),
]
products = [("智能终端", 3200), ("数据平台年费", 48000), ("自动化实施服务", 26000),
            ("设备维保包", 12000), ("云资源包", 8500)]
owners = ["张敏", "李强", "王磊", "刘洋", "陈静", ""]

def messy_date(d):
    return random.choice([d.isoformat(), d.strftime("%Y/%m/%d"),
                          f"{d.year}年{d.month}月{d.day}日", d.strftime("%d-%m-%Y")])

def messy_money(v):
    return random.choice([str(v), f"¥{v:,}", f"{v:,}元", f"{v/10000:.2f}万元", f" {v} "])

def messy_name(c):
    return random.choice([c[0], c[1], c[1] + "公司", " " + c[0] + " "])

orders = []
start = date(2026, 10, 1)
for i in range(1, 221):
    c = random.choice(customers)
    p, price = random.choice(products)
    qty = random.randint(1, 20)
    amount = qty * price
    d = start + timedelta(days=random.randint(0, 75))
    row = [f"SO{20260000+i}", messy_name(c), p, qty, messy_money(amount),
           messy_date(d), random.choice(owners), ""]
    orders.append(row)

# 预埋异常：重复、负数、金额不符、缺客户、错别字
orders[10] = list(orders[9])
orders[25][3] = -3
orders[40][4] = "¥999"
orders[55][1] = ""
orders[70][1] = "华东智造有限公事"
orders[85][5] = "2026-13-40"
orders[100][6] = ""
orders[120][2] = "智能终端（旧）"

payments = []
for i in range(1, 161):
    c = random.choice(customers)
    amount = random.choice([8500, 12000, 26000, 32000, 48000, 64000])
    d = start + timedelta(days=random.randint(5, 85))
    payments.append([messy_name(c), messy_money(amount), messy_date(d),
                     random.choice(["银行转账", "承兑汇票", "对公转账", "电汇"]),
                     random.choice(["", "", "已确认", "延期至下月", "疑似重复录入"])])
payments[15] = list(payments[14])
payments[30][1] = "-12000"
payments[45][0] = "南方云服科技有限公"

with open(RAW / "orders.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["订单编号", "客户单位", "产品名称", "数量", "订单金额", "下单日期", "负责人", "备注"])
    w.writerows(orders)

with open(RAW / "payments.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["公司名称", "回款金额", "回款日期", "付款方式", "备注"])
    w.writerows(payments)

with open(RAW / "customers.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["标准客户名称", "客户别名", "行业", "区域", "客户等级"])
    w.writerows(customers)

print(f"订单 {len(orders)} 行，回款 {len(payments)} 行，客户主数据 {len(customers)} 行")
print(f"已写入 {RAW}")
