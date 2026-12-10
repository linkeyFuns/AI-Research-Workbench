# 工作流端到端案例

两个节点的真实 DAG：上游产出可编辑 SVG，下游把它作为素材装入汇报页。
节点之间是真实数据流，不是两个互不相干的任务。

```text
数据集 ds-simulated-spectrum（模拟数据）
    ↓
节点 figure  →  outputs/spectrum/figure.svg
    ↓
节点 deck    →  outputs/panel/figure.svg + outputs/deck/presentation.pptx
```

## 数据性质

输入数据与 [最小闭环案例](../minimal_loop/README.md) 相同，由
`examples/minimal_loop/data/make_simulated_spectrum.py` 按解析式生成，是**模拟数据**。

## 运行

```powershell
python examples/workflow/run_workflow.py --workspace D:\ResearchWorkspace\wf
```

脚本会初始化工作区、登记项目与数据集、把任务模板与工作流定义复制进工作区，
再执行 `rwb workflow validate` → `rwb workflow run` → `rwb workflow status`。

## 实际运行结果（2026-12-10，Windows 11 + CPython 3.13.17）

| 项目 | 结果 |
| --- | --- |
| 拓扑顺序 | `figure → deck` |
| 工作流状态 | `succeeded` |
| 节点状态 | `figure: succeeded`，`deck: succeeded` |
| 下游产物 | `outputs/panel/figure.svg` 与上游 SVG 字节一致 |
| 汇报页 | 3 页，含 1 张来自上游的图 |

### 缓存行为（实测）

| 第二次运行的条件 | 节点状态 |
| --- | --- |
| 相同 `--code-revision` | 两个节点均为 `cached` |
| 不同 `--code-revision` | 两个节点均重新执行 |
| 原始数据内容变化 | 两个节点均重新执行 |

缓存键包含工具名、工具版本、代码版本、输入内容摘要、参数与环境，不含文件名。

## 工作流定义要点

- 节点 `figure` 的输入 `raw` 指向工作区内的登记数据，`input_bindings` 把它绑定到任务模板的输入 `spectrum`。
- 节点 `deck` 通过 `from_node: figure` / `from_output: figure` 读取上游产物。
- 任务模板本身不被修改；适配器在运行时写出带绑定路径的副本再执行。

## 未解决问题

| 问题 | 状态 |
| --- | --- |
| 外部科研软件适配器 | **未实现**：ArSpecTwin 与 spectra-platform 的命令尚未实际执行，未注册适配器 |
| 并行执行 | **未实现**：第一阶段为稳定串行执行 |
| 人工审核节点 | 引擎支持 `requires_review`，本案例未启用 |

## 测试

```powershell
python -X utf8 -m pytest tests/integration/test_workflow_example.py -q
```

覆盖：依赖顺序、下游确实消费上游产物、汇报页嵌入上游图、相同代码版本复用缓存、
代码版本变化强制重跑、原始数据变化使缓存失效。
