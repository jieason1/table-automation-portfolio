# 表格数据清洗与自动化报表（Table Data Cleaning & Automated Reporting）

把业务部门手工维护的订单/回款表格，变成一条可定时自动运行的流水线：
原始表 → 清洗标准化 → 客户名称归一 → 异常校验 → Excel 报表 → AI 解读（带数字核对），
由 n8n 编排触发（手动 + 每天 09:00 定时）。

> 数据说明：本仓库全部为模拟数据（订单 220 行、回款 160 行、客户主数据 12 家），
> 刻意植入了真实业务中常见的脏数据：金额多种写法、日期四种格式、客户别名/错别字/截断名、
> 完全重复行、负数数量与回款、无效日期、关键字段空值等。不含任何真实企业或客户数据。

## 业务背景

企业内部运营中，订单与回款数据常以非标准格式散落在表格里：金额写成「5.76万元」「¥64,000」，
日期有四种写法，客户名称有别名、简称、错别字。人工清洗每周重复劳动，且口径不一致、容易出错。
本项目把这套流程自动化，并确立三条原则：

1. **确定性计算归程序，AI 只做表达**：金额、日期、归一、汇总全部用 Python 规则完成；
   AI 只负责把汇总结果写成解读文字，且每个数字必须通过程序核对。
2. **不能确定的不猜**：错别字、截断名、无效日期不自动修正，进异常清单等人工确认，不删除、不改值。
3. **口径先行**：报表数字必须能回答「哪些行算进去了、哪些没算、为什么」。

## 架构

```
data/raw/orders.csv ──┐
data/raw/payments.csv ┼─→ clean.py（金额/日期标准化）
data/raw/customers.csv┘   normalize_customer.py（客户归一：别名对照表）
                          build_report.py（去重→异常拆分→汇总分组→Excel 7 sheet）
                          ai_interpret.py（事实清单提示词 → DeepSeek API 生成解读 → 数字核对）
n8n 工作流 table-report-pipeline：Manual/Schedule Trigger → Execute Command 运行流水线

![n8n 工作流](docs/n8n_workflow.png)
```

## 关键结果（模拟数据实测）

| 指标 | 结果 |
|---|---|
| 客户归一匹配率 | 订单 218/220（99.1%）、回款 159/160（99.4%），待确认仅 3 行 |
| 纳入报表 | 订单 214 行 / 37,492,900 元；回款 157 笔 / 4,800,500 元 |
| 异常清单 | 9 行（重复副本、待确认客户、无效日期、数量≤0、金额异常候选、负数回款） |
| 分组一致性 | 按区域/产品/客户/月份四种分组金额合计均等于总计 |
| AI 解读核对 | 解读中全部数字与事实清单一致；故意改错数字可被程序拦截 |
| 自测覆盖 | 金额/日期 14 条、客户归一 10 条、数字核对 3 条，全部通过 |

口径说明：完全重复行保留一行；待确认客户、无效日期、数量≤0、金额异常候选、负数回款
不纳入报表金额，进异常清单；负责人为空（32 行）只提醒、照常纳入。
回款未关联订单号，12.80% 只能称「期间回款订单比」，不冒充回款率。

## 运行方式

环境：Python 3.10+，依赖 `pandas`、`openpyxl`（见 requirements.txt）。

```bash
pip install -r requirements.txt
python -X utf8 src/build_report.py     # 生成 output/automated_report.xlsx
python -X utf8 src/ai_interpret.py     # 调 DeepSeek API 生成 AI 解读并核对数字（需设置环境变量 DEEPSEEK_API_KEY；未设置时只生成提示词）
```

一键运行：Windows 双击 `run_report.bat`，macOS/Linux 执行 `./run_report.sh`，
依次生成报表并核对 AI 解读。

各模块自测：`python src/clean.py`、`python src/normalize_customer.py`。

n8n 编排（可选）：`docs/n8n_workflow.json` 是可直接导入的工作流
（n8n 界面 Import from File），导入后把 Execute Command 节点命令中的
`REPLACE_WITH_PROJECT_PATH` 换成本机项目路径即可，含手动触发与每天 09:00 定时触发。
注意：Execute Command 节点在新版 n8n 默认禁用，启动时需设置环境变量 `NODES_EXCLUDE=[]`；
Windows 下加 `-X utf8` 避免中文输出乱码。

## 目录结构

- `src/` 代码：clean（标准化）、normalize_customer（归一）、build_report（流水线+报表）、
  ai_interpret（AI 解读核对）、generate_sample_data（模拟数据生成，可复现）
- `data/raw/` 模拟原始数据（orders / payments / customers）
- `output/` 产出样例：automated_report.xlsx（7 个工作表）、AI 解读与提示词、待确认清单
- `docs/` n8n 工作流截图与可导入的 workflow JSON

## 作者背景

市场营销专业，企业大客户销售/营销业务岗在职，日常处理 SAP/OA 订单状态，并手工对照不同客户对同一发动机零部件的不同叫法与公司标准术语。
本项目源于工作中「不同客户对同一零部件称呼不一、需手工对照标准术语核对」的痛点，将同类「非标准叫法—标准名称」映射问题（本项目为客户名称归一）做成自动化流水线。
