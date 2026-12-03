---
title: 工作站基础包构建与清单维护
version: '0.2'
updated: '2026-12-03'
status: active
scope: 按 MANIFEST.sha256 构建可移植工作站 ZIP
source: 工作站 v2.70 的既有包清单与复核记录
---

# 工作站基础包构建与清单维护

## 构建原则

`MANIFEST.sha256` 同时定义交付包的文件范围及每个文件的 SHA-256。构建器只打包清单中列出的文件，不递归收集工作区中的所有文件，因此临时输出、旧 ZIP、缓存和未登记材料不会被意外带入。新增交付文件必须显式加入清单；修改现有文件后须刷新清单摘要。

构建器使用 Python 标准库，不依赖第三方包。清单路径拒绝盘符、绝对路径、父目录跳转和非规范路径；清单指向工作站根目录以外的符号链接也会拒绝。输出 ZIP 必须位于工作站根目录之外，避免覆盖已登记文件。ZIP 条目使用固定时间戳和排序后的路径，构建后检查归档 CRC、文件数与预期成员集合。归档根目录固定为 `AI-Research-Workbench/`。

## 首次新增文件并构建

从工作站根目录执行；`--add` 只登记明确列出的新文件，`--refresh-manifest` 会刷新清单中既有文件的摘要：

```powershell
python -X utf8 04_Toolkit/build_workbench_package.py `
  --root . `
  --output ..\AI-Research-Workbench-v2.71.zip `
  --refresh-manifest `
  --add 04_Toolkit/build_workbench_package.py `
  --add 04_Toolkit/PACKAGE_BUILD.md
```

输出 JSON 给出 ZIP 路径、文件数、归档条目数、体积、SHA-256 和 CRC 检查状态。分享 ZIP 前，应保存该 SHA-256 并按工作站质量流程检查所需工具组。

## 后续修改

若清单内的工作站文件有改动，构建前使用 `--refresh-manifest` 更新摘要。若只需重建而清单未变，省略此开关；此时摘要不匹配会中止构建。新增文件须逐项提供 `--add`，不允许自动扫描整棵目录并扩大包范围。

若清单文件被手动编辑，保留 UTF-8 编码、每行一条 64 位小写 SHA-256、两个空格和工作站根目录相对路径；不得登记 ZIP 文件本身或 `MANIFEST.sha256` 自身。

## 自动回归检查

使用 Python 标准库 `unittest` 覆盖摘要漂移拒绝、隐式新增拒绝、Windows 盘符/父目录路径和重复路径拒绝、工作站内输出拒绝、越界符号链接拒绝、显式新增文件、ZIP 成员集合、CRC 与重复构建字节一致性：

```powershell
python -X utf8 -m unittest discover -s 04_Toolkit/tests -p "test_*.py" -v
```

Windows CPython 3.13 环境运行 8 项，其中 7 项通过，符号链接用例因该环境不允许创建链接而跳过。WSL2 Ubuntu 24.04.5 / CPython 3.12.3 同一命令运行 8 项全部通过，包含越界符号链接检查。两组运行结果只验证测试定义的打包行为，不构成全工作站跨设备验证。
