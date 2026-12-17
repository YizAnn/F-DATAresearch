# F-DATA：超算作业风险排序

在每轮只能检查少量排队作业时，先看申请节点最多的，还是先看预期资源负担最大的？这个研究使用日本富岳（Fugaku）的公开作业记录，在固定审核规则下比较风险排序策略。

**时间外测试：2022 年 4 月至 2023 年 3 月，7,528,975 条记录。** 主模型选中 159,279 条作业（2.12%），覆盖 60.76% 的非零退出关联节点小时；申请节点数基线覆盖 52.70%，增量 8.06 个百分点（配对 7 日区块 Bootstrap 95% 工作区间 [7.04, 9.13]）。这里的覆盖是历史回放指标，不是实际节省的资源。

![每月覆盖率增量](figures/monthly-coverage.svg)

## 研究问题

只预测非零退出概率，可能忽略不同作业涉及的资源规模。本文将目标定义为非零退出关联的实际分配节点小时，估计其条件期望，再用于有限容量的作业排序。

主方法使用申请节点数和提交时已经成熟的账号历史：以 30 天窗口估计单位申请节点负担，对历史较少的账号向全局均值收缩，再乘回当前申请规模。分数在提交时冻结；当前作业的实际分配节点、退出码和运行时长不进入预测分数。

## 结果

| 方法 | 正式测试覆盖率 |
|---|---:|
| 申请节点数 | 52.70% |
| 历史原始负担收缩均值 | 57.45% |
| 历史非零退出概率 × 申请节点数 | 59.60% |
| CatBoost 两阶段 | 59.49% |
| LightGBM 归一化 Tweedie | 60.19% |
| 账号与规模交叉收缩 | 60.59% |
| 主模型 | 60.76% |

主模型相对节点数基线 12 个月均领先；相对已利用历史概率的基线，增量为 1.16 个百分点。固定每小时计划名额为 20，将检查频率由每小时一次改为每 15 分钟一次（每次 5 个名额），覆盖率达到 67.83%。两种树模型的 MAE、RMSE 更低；主模型优势也明显集中于部分账号。详见[完整结果说明](docs/results.md)，包括负结果、测量误差敏感性及推断范围。

## 代码与数据

| 路径 | 内容 |
|---|---|
| [design.md](design.md) | 信息时点、候选集合、评价口径 |
| [src/ranking.py](src/ranking.py) | 提交时滚动历史、收缩评分、确定性并列处理、堆式队列回放参考实现 |
| [tests/](tests/) | 时间边界、未来信息隔离、重复键、堆与直接扫描一致性测试 |
| [data/](data/) | 冻结实验的聚合摘录：月度覆盖率、45 格开发参数面、配对区间、预测误差、敏感性 |
| [scripts/draw_monthly.py](scripts/draw_monthly.py) | 根据汇总数据重绘月度图 |

Python 3.10+，参考代码与测试只依赖标准库：

```bash
python examples/queue_demo.py
PYTHONPATH=src python -m unittest discover -s tests -v
python scripts/draw_monthly.py
```

Windows PowerShell 可先设置 `$env:PYTHONPATH = "src"`，再运行测试命令。

此仓库是研究展示版：聚合结果来自已完成的正式实验；参考代码按冻结算法整理，并非完整的 Numba 大规模执行器。示例和单元测试使用人工数据，不冒充真实验证。当前不包含原始数据、逐作业预测、完整课程报告或完整端到端复现环境。

数据来源：[F-DATA (Zenodo)](https://doi.org/10.5281/zenodo.11467483) · [原始数据论文，Scientific Data (2025)](https://doi.org/10.1038/s41597-025-05633-1)。

## English

Resource-aware job ranking under a limited review budget. A submission-time rolling shrinkage score improved coverage of observed nonzero-exit-associated allocated node-hours from 52.70% to 60.76% in a 12-month out-of-time replay on Fugaku workload data. The repository provides a readable reference implementation, synthetic tests and selected empirical aggregates. Coverage is not evidence of avoided losses or the effect of a deployed intervention.
