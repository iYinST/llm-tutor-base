---
title: "最小回测循环"
objective: "把交易信号和收益率组合起来，计算一个策略净值序列。"
estimated_minutes: 35
status: ready
locator: "lesson:02-mini-backtest"
---

# 最小回测循环

<!-- tutor:02-mini-backtest#why-it-matters -->
## Why It Matters

信号本身不告诉我们赚了多少钱。回测的目标是把“什么时候持有”与“市场怎么变化”结合起来，得到策略收益路径。

<!-- tutor:02-mini-backtest#core-idea -->
## Core Idea

如果今天收盘后才知道今天的信号，那么这个信号通常只能用于下一期收益。最小回测也要避免使用未来信息。

<!-- tutor:02-mini-backtest#worked-example -->
## Worked Example

下面代码把价格转成收益率，再用上一期信号乘以本期收益率，得到策略收益率。

<!-- tutor:02-mini-backtest#code-backtest-example -->
```python
prices = [100, 101, 102, 101, 103, 105, 104, 106]
signals = [0, 0, 0, 0, 1, 1, 1, 1]

returns = [0]
for i in range(1, len(prices)):
    returns.append((prices[i] - prices[i - 1]) / prices[i - 1])

strategy_returns = [0]
for i in range(1, len(returns)):
    previous_signal = signals[i - 1]
    strategy_returns.append(previous_signal * returns[i])

equity = [1.0]
for r in strategy_returns[1:]:
    equity.append(equity[-1] * (1 + r))

print("returns:", [round(r, 4) for r in returns])
print("strategy_returns:", [round(r, 4) for r in strategy_returns])
print("equity:", [round(v, 4) for v in equity])
```

<!-- tutor:02-mini-backtest#common-mistakes -->
## Common Mistakes

- 用当天信号乘以当天收益，造成前视偏差。
- 只看最终收益，不看路径中的回撤。
- 忽略交易成本和滑点。

<!-- tutor:02-mini-backtest#recap -->
## Recap

最小回测的关键不是复杂，而是时间顺序正确。先保证信号、收益率和持仓的时间关系合理，再逐步加入成本、风控和更多指标。
