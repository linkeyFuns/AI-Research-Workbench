# 最小科研闭环案例

一个可执行、可测试、有证据的最小端到端案例：

```text
初始化私有科研工作区 → 创建项目 → 登记实验 → 登记数据
→ 调用现有绘图工具 → 生成可编辑图件 → 登记 Artifact
→ 生成来源与运行记录 → 机器质量检查 → 保留人工审核待办 → 查询完整证据链
```

## 数据性质

`data/simulated_spectrum.csv` 由 [`data/make_simulated_spectrum.py`](data/make_simulated_spectrum.py)
按文件内写明的解析式生成，是**模拟数据**，不对应任何真实仪器、放电条件或实验结果。

## 运行

需要先安装本仓库包（见 [AGENTS.md](../../AGENTS.md) 的安装命令）。

```powershell
python examples/minimal_loop/run_demo.py --workspace D:\ResearchWorkspace\demo
```

Linux：

```bash
python examples/minimal_loop/run_demo.py --workspace ~/ResearchWorkspace/demo
```

工作区目录必须不存在，脚本不会复用已有目录。

## 脚本实际执行的命令

| 步骤 | 命令 |
| --- | --- |
| 初始化工作区 | `rwb init <path> --id demo-workspace` |
| 创建项目 | `rwb project create --id demo-minimal-loop --title ...` |
| 登记实验 | `rwb experiment create --id exp-simulated-spectrum --project demo-minimal-loop ...` |
| 登记数据 | `rwb dataset import --id ds-simulated-spectrum --role raw --source-kind simulation ...` |
| 生成成果 | `rwb artifact generate --task <workspace>/workflows/minimal_loop/task.json ...` |
| 检查门禁 | `rwb review check art-simulated-spectrum` |
| 追溯证据链 | `rwb trace art-simulated-spectrum` |
| 校验原始数据 | `rwb dataset verify ds-simulated-spectrum` |

## 实际运行结果（2026-12-10，Windows 11 + CPython 3.13.17）

| 项目 | 结果 |
| --- | --- |
| 生成状态 | `generated` |
| 成果状态 | `machine_checked` |
| 机器检查 | `passed`（仅结构与证据映射，不含科学审查） |
| 登记文件数 | 14 |
| 发布前缺失项 | `current human approval` |
| 原始数据校验 | 通过 |
| 证据链上游 | `ds-simulated-spectrum`、一次运行记录 |
| 待人工确认 | 科学结论与来源解释、目标编辑器中的视觉复核 |

生成物（位于工作区 `artifacts/art-simulated-spectrum/<run-id>/outputs/`）：

- `spectrum/figure.svg`：25 个原生文本节点、0 个位图，可编辑矢量
- `spectrum/figure.pdf`、`spectrum/figure.png`
- `spectrum/caption.md`、`spectrum/provenance.json`、`spectrum/input.csv`
- `deck/presentation.pptx`：3 页，原生文本框 + 1 张图
- `../report.json`、`../report.md`、`../task.json`

## 未解决问题

| 问题 | 状态 |
| --- | --- |
| diagram / composite / poster 的 PDF/PNG 导出 | **blocked**：本机 Inkscape 已安装但当前会话不可执行（`WinError 5`）。本案例因此只使用不依赖 Inkscape 的数据图与 PPT 路线 |
| 人工审核 | **待办**：脚本刻意不代替人做批准，成果停留在 `machine_checked` |
| 正式发布 | **未执行**：需要绑定具体学术规范版本并完成人工批准 |

## 测试

```powershell
python -X utf8 -m pytest tests/integration -q
```

覆盖：闭环到达 `machine_checked` 且保留人工待办、证据链关联、SVG 可编辑性、
PPTX 原生对象、运行日志与报告、原始数据变更后产物标记 `stale`、失效后拒绝发布。
