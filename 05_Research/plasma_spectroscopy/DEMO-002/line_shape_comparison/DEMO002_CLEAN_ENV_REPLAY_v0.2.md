---
title: DEMO-002 随包辅助脚本干净环境复现记录
version: '0.2'
updated: '2026-12-03'
status: zip_replay_pass_csv_png_and_alignment_identical_pdf_svg_differ
scope: CPython 3.13.15 下从工作站 v2.61 ZIP 解压运行 DEMO-002 理论谱线示例，不传入外部样式/审计脚本
source: 工作站 v2.61 ZIP、12 项依赖锁及随包脚本来源摘要
---

# DEMO-002 随包辅助脚本干净环境复现记录 v0.2

## 环境和命令

- 包：`AI-Research-Workbench-v2.61.zip`，解压到 `%LOCALAPPDATA%\Temp\AI科研工作站_v2.61_DEMO002_+\142735\AI-Research-Workbench`。
- Python 环境：前序全新创建的 CPython 3.13.15 venv，依赖按 [`requirements-demo-002-lines.txt`](requirements-demo-002-lines.txt) 安装；本次运行前 `pip check` 输出 `No broken requirements found.`
- 命令从工作站父目录执行；脚本与输出均使用绝对路径：

  ```powershell
  Expand-Archive -LiteralPath .\AI-Research-Workbench-v2.61.zip -DestinationPath $extract
  & $py -X utf8 "$case\plot_profiles.py" --out $out
  ```

  没有传入 `--style-kernel` 或 `--alignment-audit`；两者由脚本按解压工作站根目录加载 `04_Toolkit/vendor/` 下的随包副本。运行退出码为 0。

## 结果

- 生成 10 个文件。归档内的 `profiles.csv` 与重跑文件 SHA-256 一致：`7782d93371abf1ffd2ee66ac2d8349263d7009384dbf7a2e1f083f680bc1015c`。
- 中英文 PNG 均与同包 `output_v2` 基准逐字节一致：中文 `4ae787e735a5d437d03ed2af824b74567c8431ea28d508229c0e09c52470619b`；英文 `fd3c7b320229728360b174bb40befeec92d31cc6fe9247cc7992ba4cdd316b63`。
- 中英文面板审计均 `PASS`，合计 fail 0、warn 0；两份对齐 JSON 与归档基准一致。
- PDF 和 SVG 仍非字节一致；`provenance.json` 也因脚本源码及随包辅助文件摘要更新而变化。不将其表述为完全字节可复现，也不推断差异原因。
- `04_Toolkit/vendor/README.md` 记录了辅助脚本源路径及 SHA-256；随包文件摘要与本机来源相同。

## 限制

本次验证范围为同一 Windows 主机、CPython 3.13.15 和 Matplotlib 3.11.1。脚本源码已随包，但 Microsoft YaHei、Arial 字体未打包；其他系统/设备和矢量编辑软件未验证。原始辅助脚本没有附许可证声明，本地来源记录不构成对外再分发授权。
