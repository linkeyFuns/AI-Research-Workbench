# 外部科研软件适配案例

两个节点分别调用已**实际执行验证**过的外部命令行接口：

```text
节点 spectra  →  spectra-platform 配方处理  →  ext_two_col.report.md
节点 arspec   →  ArSpecTwin 合成运行        →  result.json / receipt.json
```

两个仓库各自安装在独立虚拟环境中，可执行文件路径由操作者显式传入，
**不来自工作流定义文件**，因此工作流无法指定任意命令执行。

## 运行

```powershell
python examples/external_tools/run_external.py --workspace D:\ResearchWorkspace\ext `
  --spectra-cli D:\Dev\tmp\venv-spectra\Scripts\spectra.exe `
  --spectra-version 0.23.0 `
  --arspec-cli D:\Dev\tmp\venv-arspec\Scripts\arspec.exe
```

样例光谱默认取自 `spectra-platform/poc/_p2/in/ext_two_col.csv`，可用 `--sample` 覆盖。

## 实际运行结果（2026-12-10，Windows 11）

| 节点 | 状态 | 产物 |
| --- | --- | --- |
| `spectra` | `succeeded` | `ext_two_col.report.md` |
| `arspec` | `succeeded` | `result.json`、`receipt.json` |

ArSpecTwin 标准输出为 JSON，含 `artifact_count`、`manifest_sha256`、`receipt_sha256`、
`status` 与 `synthetic_test_only`。

## 科学局限（写入运行记录）

- spectra-platform 声明**不判断物理对错**，只保证口径一致、可复现、限制可见。
- ArSpecTwin 的合成运行声明 **no scientific validation is implied**，`synthetic_test_only` 为真。
- 两者都不构成对本工作站的科学结论。

## 未解决问题

| 问题 | 状态 |
| --- | --- |
| ArSpecTwin 专有许可条款 | **未核验**：本仓库调用其 CLI 的具体限制尚未确认 |
| Linux 验证 | **未执行**：两个外部 CLI 只在 Windows 上实际运行过 |
| 完整数据 Schema | 未逐字段读取；适配器只依赖已实测的命令参数与清单字段 |

## 测试

```powershell
$env:RWB_SPECTRA_CLI = "D:\Dev\tmp\venv-spectra\Scripts\spectra.exe"
$env:RWB_ARSPEC_CLI  = "D:\Dev\tmp\venv-arspec\Scripts\arspec.exe"
python -X utf8 -m pytest tests/integration/test_external_tools.py -q
```

未配置这两个环境变量时测试整体跳过，不报告为通过。
