"""第 4 周练习骨架：自动报表。

任务：把第 2/3 周的清洗、归一、异常校验串成流水线，
一键生成 output/automated_report.xlsx。
口径：重复副本、待确认客户、无效日期、数量<=0、金额异常候选、负数回款
不纳入报表，进异常清单；负责人为空只提醒，照常纳入。
"""
from pathlib import Path

import pandas as pd

from clean import parse_date, parse_money
from normalize_customer import build_name_map, normalize_customer

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "output"


def load_and_clean():
    master = pd.read_csv(RAW / "customers.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    name_map = build_name_map(list(zip(master["标准客户名称"], master["客户别名"])))

    orders = pd.read_csv(RAW / "orders.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    orders["客户名称_归一后"] = orders["客户单位"].apply(lambda x: normalize_customer(x, name_map))
    orders["订单金额_清洗后"] = orders["订单金额"].apply(parse_money)
    orders["下单日期_清洗后"] = orders["下单日期"].apply(parse_date)
    orders["数量_num"] = pd.to_numeric(orders["数量"], errors="coerce")

    payments = pd.read_csv(RAW / "payments.csv", dtype=str, keep_default_na=False, encoding="utf-8-sig")
    payments["客户名称_归一后"] = payments["公司名称"].apply(lambda x: normalize_customer(x, name_map))
    payments["回款金额_清洗后"] = payments["回款金额"].apply(parse_money)
    payments["回款日期_清洗后"] = payments["回款日期"].apply(parse_date)

    return orders, payments, master


def split_valid_and_anomalies(orders, payments):
    anomalies = []

    order_cols = ["订单编号", "客户单位", "产品名称", "数量", "订单金额", "下单日期", "负责人", "备注"]
    for _, r in orders[orders.duplicated(subset=order_cols, keep="first")].iterrows():
        anomalies.append({"来源表": "订单表", "异常类型": "完全重复",
                          "关键字段原文": r["订单编号"], "原因": "与另一行完全重复，只保留一行"})
    orders = orders.drop_duplicates(subset=order_cols, keep="first")

    pay_cols = ["公司名称", "回款金额", "回款日期", "付款方式", "备注"]
    for _, r in payments[payments.duplicated(subset=pay_cols, keep="first")].iterrows():
        anomalies.append({"来源表": "回款表", "异常类型": "完全重复",
                          "关键字段原文": r["公司名称"], "原因": "与另一行完全重复，只保留一行"})
    payments = payments.drop_duplicates(subset=pay_cols, keep="first")

    def order_reason(r):
        if pd.isna(r["客户名称_归一后"]):
            return ("客户待确认", "客户名称无法归一")
        if pd.isna(r["下单日期_清洗后"]):
            return ("无效日期", "日期无法解析")
        if r["数量_num"] <= 0:
            return ("数量异常", "数量<=0")
        if r["订单金额_清洗后"] <= 1000 and r["数量_num"] > 1:
            return ("金额异常候选", "金额<=1000且数量>1")
        return None

    valid = []
    for _, r in orders.iterrows():
        reason = order_reason(r)
        if reason:
            anomalies.append({"来源表": "订单表", "异常类型": reason[0],
                              "关键字段原文": r["订单编号"], "原因": reason[1]})
        else:
            valid.append(r)
    valid_orders = pd.DataFrame(valid)

    def pay_reason(r):
        if pd.isna(r["客户名称_归一后"]):
            return ("客户待确认", "客户名称无法归一")
        if r["回款金额_清洗后"] < 0:
            return ("负数回款", "回款金额<0")
        return None

    valid = []
    for _, r in payments.iterrows():
        reason = pay_reason(r)
        if reason:
            anomalies.append({"来源表": "回款表", "异常类型": reason[0],
                              "关键字段原文": r["公司名称"], "原因": reason[1]})
        else:
            valid.append(r)
    valid_payments = pd.DataFrame(valid)

    return valid_orders, valid_payments, anomalies


def summarize(valid_orders, valid_payments):
    order_amount = valid_orders["订单金额_清洗后"].sum()
    pay_amount = valid_payments["回款金额_清洗后"].sum()
    return {
        "纳入订单行数": len(valid_orders),
        "订单数量合计": int(valid_orders["数量_num"].sum()),
        "订单金额合计": order_amount,
        "纳入回款行数": len(valid_payments),
        "回款金额合计": pay_amount,
        "期间回款订单比": pay_amount / order_amount if order_amount else None,
    }


def group_sum(df, group_col, amount_col):
    result = df.groupby(group_col).agg(行数=(amount_col, "count"), 金额合计=(amount_col, "sum"))
    return result.sort_values("金额合计", ascending=False).reset_index()


def write_excel(summary, groups, anomalies, log_lines, out_path):
    from openpyxl.styles import Font, PatternFill
    from openpyxl.utils import get_column_letter

    OUT.mkdir(exist_ok=True)
    summary_df = pd.DataFrame([{"指标": k, "数值": v} for k, v in summary.items()])
    anomalies_df = pd.DataFrame(anomalies)
    log_df = pd.DataFrame([{"处理日志": line} for line in log_lines])

    sheets = {"汇总": summary_df}
    sheets.update(groups)
    sheets["异常清单"] = anomalies_df
    sheets["处理日志"] = log_df

    with pd.ExcelWriter(out_path, engine="openpyxl") as writer:
        for name, df in sheets.items():
            df.to_excel(writer, sheet_name=name, index=False)
        for name, df in sheets.items():
            ws = writer.sheets[name]
            ws.freeze_panes = "A2"
            for col_idx, col in enumerate(df.columns, start=1):
                cell = ws.cell(row=1, column=col_idx)
                cell.font = Font(bold=True)
                cell.fill = PatternFill("solid", fgColor="D9E2F3")
                ws.column_dimensions[get_column_letter(col_idx)].width = max(14, len(str(col)) * 2 + 4)
            for row in ws.iter_rows(min_row=2):
                for cell in row:
                    if isinstance(cell.value, (int, float)) and abs(cell.value) >= 1000:
                        cell.number_format = '#,##0'
        writer.sheets["异常清单"].auto_filter.ref = writer.sheets["异常清单"].dimensions


if __name__ == "__main__":
    from datetime import datetime

    orders, payments, master = load_and_clean()
    valid_orders, valid_payments, anomalies = split_valid_and_anomalies(orders, payments)
    summary = summarize(valid_orders, valid_payments)
    print("纳入订单:", len(valid_orders), "行，金额合计:", summary["订单金额合计"])
    print("纳入回款:", len(valid_payments), "行，金额合计:", summary["回款金额合计"])
    print("异常清单:", len(anomalies), "行")

    region_map = dict(zip(master["标准客户名称"], master["区域"]))
    valid_orders = valid_orders.copy()
    valid_orders["区域"] = valid_orders["客户名称_归一后"].map(region_map)
    valid_orders["月份"] = valid_orders["下单日期_清洗后"].str[:7]

    groups = {
        "按区域": group_sum(valid_orders, "区域", "订单金额_清洗后"),
        "按产品": group_sum(valid_orders, "产品名称", "订单金额_清洗后"),
        "按客户": group_sum(valid_orders, "客户名称_归一后", "订单金额_清洗后"),
        "按月": group_sum(valid_orders, "月份", "订单金额_清洗后"),
    }
    owner_empty = int((orders["负责人"].str.strip() == "").sum())
    log_lines = [
        f"运行时间: {datetime.now():%Y-%m-%d %H:%M:%S}",
        f"原始行数: 订单 {len(orders)} 行, 回款 {len(payments)} 行",
        f"纳入报表: 订单 {len(valid_orders)} 行, 回款 {len(valid_payments)} 行",
        f"异常清单: {len(anomalies)} 行（不纳入报表，未删除）",
        f"负责人为空（提醒）: {owner_empty} 行，照常纳入",
        "口径: 去重保留一行; 待确认客户/无效日期/数量<=0/金额异常候选/负数回款进异常清单",
        "期间回款订单比仅为期间口径，回款未关联订单号，不能叫回款率",
    ]
    out_path = OUT / "automated_report.xlsx"
    write_excel(summary, groups, anomalies, log_lines, out_path)
    print("报表已生成:", out_path)