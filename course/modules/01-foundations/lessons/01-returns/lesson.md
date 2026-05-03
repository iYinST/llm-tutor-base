---
title: "收益率的最小例子"
objective: "理解简单收益率的计算方式，并运行一个 Python 示例。"
estimated_minutes: 20
status: ready
locator: "lesson:01-returns"
---

# 收益率的最小例子

<!-- tutor:01-returns#why-it-matters -->
## Why It Matters

量化金融里很多分析都从价格变化开始。最简单的收益率定义是：

```text
return = (new_price - old_price) / old_price
```

<!-- tutor:01-returns#core-idea -->
## Core Idea

如果某资产从 100 涨到 105，那么简单收益率是 5%。这个定义很朴素，但它会成为后续组合收益、风险指标和策略回测的基础。

<!-- tutor:01-returns#worked-example -->
## Worked Example

<!-- tutor:01-returns#code-return-example -->
```python
old_price = 100
new_price = 105
simple_return = (new_price - old_price) / old_price
print(f"Simple return: {simple_return:.2%}")
```

<!-- tutor:01-returns#common-mistakes -->
## Common Mistakes

- 把价格差 `5` 当成收益率 `5%`。
- 忘记除以初始价格。
- 混淆简单收益率和对数收益率。

<!-- tutor:01-returns#recap -->
## Recap

简单收益率衡量的是相对变化，而不是绝对价格差。
