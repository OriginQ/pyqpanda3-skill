---
tags: [KL散度, KL_divergence, KL divergence, 概率分布, 零值限制, 数据剔除, 概率和不为1, 分布平滑, 量子信息模块, analysis, 距离度量, 禁止零值]
summary: 说明 pyqpanda3 量子信息模块中 KL_divergence 工具函数的限制：传入的两个概率分布禁止含有零值，否则会静默剔除对应索引数据，导致概率和不为 1
---

# KL 散度使用限制说明

## 1. 问题描述

pyqpanda3 的 `KL_divergence` 工具函数要求传入的两个概率分布必须满足两个条件：

1. **两个分布都必须归一化**（概率和为 1）
2. **两个分布中都不能包含零值**

## 2. 底层行为

如果存在零值，函数会**同时剔除两个分布对应索引的数据**，进而导致另一个分布的概率和不为 1，计算结果不再具有数学意义。

例如：

```
P = [0.5, 0.0, 0.5]
Q = [0.3, 0.4, 0.3]
```

如果第 2 项（索引 1）为 0，函数会剔除所有分布索引 1 的数据，变为：

```
P' = [0.5, 0.5]   ← 和为 1，正常
Q' = [0.3, 0.3]   ← 和为 0.6，概率和不为 1！
```

## 3. 解决方案

在调用 `KL_divergence` 前，对分布做平滑处理，消除零值。

推荐方法：将零值替换为一个极小正数 ε（如 `1e-12`），然后重新归一化。

```python
def smooth_distribution(p: list[float], eps: float = 1e-12) -> list[float]:
    p = [max(x, eps) for x in p]
    s = sum(p)
    return [x / s for x in p]
```

## 4. 反例与对比

<代码>from pyqpanda3.quantum_info import KL_divergence

# case 1: p 不归一 (sum=0.5), q 归一
try: KL_divergence([0.3,0.2],[0.5,0.5])
except Exception as e: print('case1:', str(e)[-90:])

# case 2: p 归一, q 不归一 (sum=0.5)
try: KL_divergence([0.5,0.5],[0.3,0.2])
except Exception as e: print('case2:', str(e)[-90:])

# case 3: p=[0,1] (sum=1, 合法但含 0), q=[.5,.5] (sum=1)
try: KL_divergence([0.0,1.0],[0.5,0.5])
except Exception as e: print('case3:', str(e)[-90:])

# case 4: p=[.5,.5], q=[0,1] (sum=1, 含 0)
try: KL_divergence([0.5,0.5],[0.0,1.0])
except Exception as e: print('case4:', str(e)[-90:]) <输出>from pyqpanda3.quantum_info import KL_divergence

# case 1: p 不归一 (sum=0.5), q 归一
try: KL_divergence([0.3,0.2],[0.5,0.5])
except Exception as e: print('case1:', str(e)[-90:])

# case 2: p 归一, q 不归一 (sum=0.5)
try: KL_divergence([0.5,0.5],[0.3,0.2])
except Exception as e: print('case2:', str(e)[-90:])

# case 3: p=[0,1] (sum=1, 合法但含 0), q=[.5,.5] (sum=1)
try: KL_divergence([0.0,1.0],[0.5,0.5])
except Exception as e: print('case3:', str(e)[-90:])

# case 4: p=[.5,.5], q=[0,1] (sum=1, 含 0)
try: KL_divergence([0.5,0.5],[0.0,1.0])
except Exception as e: print('case4:', str(e)[-90:]) <说明>以上 4 个 case 全部触发异常，但根因分为两类：

- **case 1 & 2（不归一化）：** 直接因概率和不等于 1 被 `KL_divergence` 拒绝。`KL_divergence` 要求每个输入分布严格归一化（和为 1），不归一化的输入会在入口处被检查并抛出异常。

- **case 3 & 4（含零值）：** 分布看似归一化（`[0,1]` 和 `[0.5,0.5]` 的和都是 1），但零值的存在触发了剔除机制：函数会移除所有分布中对应索引的数据。剔除后，被剔除侧中原本非零的分布（如 case 4 中 `q=[0,1]` 剔除了索引 0，保留 `[1.0]`）仍归一化，但另一侧（`p=[0.5,0.5]` 变为 `[0.5]`）的和变为 0.5，不再归一化，进而抛出异常。

**关键结论：**

1. 即使分布形式上和为 1，零值的存在也会通过剔除机制间接破坏归一化，最终导致异常。
2. 传入 `KL_divergence` 前，必须先对分布做平滑处理，确保**无零值且归一化**。
3. 推荐的平滑方式是将零值替换为极小正数 ε 后重新归一化（见第 3 节的 `smooth_distribution` 函数）。
