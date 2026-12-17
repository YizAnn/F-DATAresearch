# F-DATA：超算作业风险排序

在每轮只能检查少量排队作业时，先看申请节点最多的，还是先看潜在资源负担最大的？这项课程研究用日本 Fugaku 的公开作业记录做时间回放，把两种排序放在同一计划审核规则下比较。

**正式验证（2022 年 4 月至 2023 年 3 月）：** 历史负担法覆盖了 **60.76%** 的非零退出关联节点小时，按申请节点数排序覆盖 **52.70%**，差 **8.06 个百分点**。评估覆盖 7,528,975 条发布记录。覆盖是回放中的排序指标，不是实际节省，也不是故障率。

## 为什么不只看申请节点数？

节点数描述规模，却不描述同等规模作业之间的风险差异。另一方面，只按非零退出概率排，也可能把小作业排在关联资源负担更大的作业之前。我们的分数把两者接起来：

> 当前申请节点数 × 账号历史的单位申请节点平均负担（对样本少的账号向总体收缩）

新作业的实际分配量、结束时间与退出码都没有进入排序分数。历史只用已经结束且标签至少成熟 24 小时的作业。

## 12 个月结果

![12 个月的历史负担法与节点数基线覆盖率差值](figures/monthly-coverage.svg)

| 对比 | 时间外覆盖率 | 相对申请节点数排序 |
|---|---:|---:|
| 申请节点数 | 52.70% | — |
| 历史非零退出概率 × 申请节点数 | 59.60% | +6.89 个百分点 |
| 历史单位申请节点负担 × 申请节点数（主方法） | 60.76% | +8.06 个百分点 |

主方法对节点数基线 12 个月均领先；采用 7 日区块并按冻结协议调整后，单侧增量下界为 **+6.96 个百分点**。最有意思的对照是中间一行：相对已经利用历史退出概率的基线，主方法的增量是 **+1.16 个百分点**，不是 +8.06。它回答的是更窄的问题：在考虑历史失败概率之后，直接估计资源负担能再增加多少覆盖。

## 可以从哪里继续读？

- [实验设计和口径](design.md)：候选作业、信息时点、分母，以及为什么预测误差与审核覆盖不同。
- [月度汇总](data/monthly-coverage.csv)和[总体汇总](data/overall-coverage.csv)：来自同一次冻结验证。用 `python3 scripts/draw_monthly.py` 可从 CSV 重生成图。
- **可运行的玩具示例**：`python3 examples/queue_demo.py`，只用 Python 标准库和人工构造的作业。它展示同一预算下两种排序为何会选不同作业，不是正式数据复现。

数据：[F-DATA v1.0 (Zenodo)](https://doi.org/10.5281/zenodo.11467483) · [Antici et al., Scientific Data (2025)](https://www.nature.com/articles/s41597-025-05633-1)

**English summary.** A frozen, resource-aware queue replay on 12 months of Fugaku workload data. The main ranking covered 60.76% of observed nonzero-exit-associated node-hours, versus 52.70% for requested-node ranking. This public study note contains aggregate tables, the figure source and a runnable synthetic example, not the original workload records or an end-to-end replay of the frozen study.
