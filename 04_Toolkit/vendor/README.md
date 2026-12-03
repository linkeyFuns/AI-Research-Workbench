---
title: 工作站随包辅助脚本来源记录
version: '0.1'
updated: '2026-12-03'
status: user_local_source_archived
scope: DEMO-002 默认绘图样式和面板对齐审计所需脚本
source: 用户本机 .workbuddy skills 中的原始 Python 文件，按字节复制
---

# 随包辅助脚本来源记录

这两份脚本为 DEMO-002 线形案例的默认绘图辅助程序。文件保存在工作站包内，使案例运行不再依赖用户目录下 `.workbuddy/skills` 的绝对路径。脚本保留原样；案例的 `plot_profiles.py` 按工作站相对路径加载它们。CLI 参数仍可用于显式覆盖。

| 工作站文件 | 本机来源（2026-12-03） | SHA-256 | 用途 |
| --- | --- | --- | --- |
| `figure-style/kernel.py` | `%USERPROFILE%\.workbuddy\skills\figure-style\kernel.py` | `d60f25bc9a4f80e568b3a1ccf2a266de26d90e1821b4efb6b60ca4c93569a16b` | Matplotlib 字体、字号、线条和导出 rcParams |
| `nature-figure/audit_panel_alignment.py` | `%USERPROFILE%\.workbuddy\skills\nature-figure\scripts\audit_panel_alignment.py` | `3fd6426506e7a72326899b90cdce0fb4e3b80ba51b75d61a7fe25266578eed13` | 面板布局几何、标签、对齐和间距审计 |

复制后与本机源文件逐字节 SHA-256 相同。来源文件未包含许可证声明；此处记录的是用户本机来源及原始摘要，不构成第三方授权声明。将工作站或此目录对外发布前，应先核对相关使用/再分发授权。字体文件未打包，目标系统仍须提供案例配置所需字体。
