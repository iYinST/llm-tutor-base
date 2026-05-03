---
title: "移动平均信号"
objective: "用短期均线和长期均线构造一个最小交易信号。"
estimated_minutes: 30
status: ready
locator: "lesson:01-moving-average-signal"
---

# 移动平均信号

<!-- tutor:01-moving-average-signal#why-it-matters -->
## Why It Matters

交易策略需要把观察转成规则。移动平均信号是最常见的入门例子，因为它把“趋势”变成了一个清晰的计算规则。

<!-- tutor:01-moving-average-signal#core-idea -->
## Core Idea

当短期均线高于长期均线时，可以把它解释为近期价格强于长期趋势，生成 `1` 作为持有信号；否则生成 `0` 作为空仓信号。

<!-- tutor:01-moving-average-signal#worked-example -->
## Worked Example

我们用纯 Python 列表计算滚动均值。真实项目里通常会用 pandas，但手写一次有助于理解规则。

<!-- tutor:01-moving-average-signal#code-signal-example -->
```python
prices = [100, 101, 102, 101, 103, 105, 104, 106]

def moving_average(values, window):
    result = []
    for i in range(len(values)):
        if i + 1 < window:
            result.append(None)
        else:
            window_values = values[i + 1 - window : i + 1]
            result.append(sum(window_values) / window)
    return result

short_ma = moving_average(prices, 3)
long_ma = moving_average(prices, 5)
signals = []

for short, long in zip(short_ma, long_ma):
    if short is None or long is None:
        signals.append(0)
    else:
        signals.append(1 if short > long else 0)

print("short_ma:", short_ma)
print("long_ma:", long_ma)
print("signals:", signals)
```

<!-- tutor:01-moving-average-signal#common-mistakes -->
## Common Mistakes

- 用未来价格计算今天的信号。
- 忘记处理均线还没有足够窗口的数据。
- 把信号当成收益，跳过回测步骤。

<!-- tutor:01-moving-average-signal#recap -->
## Recap

信号是规则输出，不是策略收益。下一步需要把信号和收益率结合起来做回测。
