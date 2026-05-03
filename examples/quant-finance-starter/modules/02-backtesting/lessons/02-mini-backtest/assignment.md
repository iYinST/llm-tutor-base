# Assignment

<!-- tutor:02-mini-backtest#assignment-add-cost -->
## Task

在示例回测里加入一个简单交易成本：当信号从 0 变成 1 或从 1 变成 0 时，扣除 `0.001`。

## Deliverable

输出加入成本前后的最终净值，并解释交易成本如何影响频繁交易策略。

## Hints

可以比较 `signals[i]` 和 `signals[i - 1]` 是否不同。
