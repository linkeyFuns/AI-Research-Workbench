---
title: 质量审查记录汇总
version: '0.4'
status: prototype
updated: '2026-12-02'
scope: 工作站 YAML 审查记录的完整性与状态一致性
source: QUALITY_CONTROL.md 六维检查与否决规则
---

# 质量审查记录汇总

从工作站根目录使用 Python 环境运行。依赖安装命令见[质量检查统一入口](QUALITY_CHECK.md)及 `requirements-quality-check.txt`。

```powershell
python -X utf8 04_Toolkit/review_inventory.py
```

程序输出 JSON，逐份列出资产版本、整体结论和记录问题。检查六个维度是否存在、状态和证据说明是否填写、已列出的证据文件是否存在、通过结论与维度状态是否一致，以及科学正确性或科研诚信否决是否同步。科学正确性与科研诚信不能标为 `not_applicable`；其他维度标为不适用时必须填写 `not_applicable_reason`。该检查只读取文件，不修改审查结论。退出码 0 表示记录检查无问题，1 表示至少一份记录有问题，2 表示目录不存在或没有审查记录。脚本异常时 Python 可返回其他非零状态。

状态字段类型无效、证据路径不合法或 YAML 内容无法解析时，程序将问题记录在对应条目中，继续处理同目录其他记录。

`--root` 可指定工作站目录，`--review-dir` 可指定待检查的 YAML 目录。证据路径始终相对于工作站根目录。该工具检查记录结构及路径存在性，科学事实、证据内容、图像质量、哈希和正式规范适用性仍需按照 [质量审查](../QUALITY_CONTROL.md) 复核。审查结论为 `needs_revision` 的记录即使结构完整，仍须整改及复审。
