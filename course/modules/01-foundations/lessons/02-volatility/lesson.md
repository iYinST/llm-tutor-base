---
title: "波动率的最小例子"
objective: "用收益率序列计算样本波动率，并理解它为什么不是价格高低本身。"
estimated_minutes: 25
status: ready
locator: "lesson:02-volatility"
---

# 波动率的最小例子

<!-- tutor:02-volatility#why-it-matters -->
## Why It Matters

收益率告诉我们一次变化有多大，波动率告诉我们一段时间内变化有多不稳定。很多风险控制、仓位管理和策略评估都会从波动率开始。

<!-- tutor:02-volatility#core-idea -->
## Core Idea

最简单的做法是先得到一组收益率，再计算这些收益率的标准差。标准差越大，说明收益率围绕均值的摆动越大。

<!-- tutor:02-volatility#worked-example -->
## Worked Example

假设某资产连续几天的收益率是 `1%`, `-2%`, `1.5%`, `0.5%`。它们的平均值不一定很高，但如果每天上下摆动很大，波动率仍然可能较高。

<!-- tutor:02-volatility#code-volatility-example -->
```python
returns = [0.01, -0.02, 0.015, 0.005]

mean_return = sum(returns) / len(returns)
variance = sum((r - mean_return) ** 2 for r in returns) / (len(returns) - 1)
volatility = variance ** 0.5

print(f"Mean return: {mean_return:.2%}")
print(f"Sample volatility: {volatility:.2%}")
```

<!-- tutor:02-volatility#common-mistakes -->
## Common Mistakes

- 直接对价格算标准差，却把它解释成收益率风险。
- 忘记收益率单位，混用 `0.01` 和 `1%`。
- 把低平均收益误认为低风险。

<!-- tutor:02-volatility#recap -->
## Recap

波动率是收益率序列的离散程度，不是价格本身的高低。先转成收益率，再讨论风险，通常更稳妥。
