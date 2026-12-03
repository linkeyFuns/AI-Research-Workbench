---
title: 六色离散系列色板预览
version: '0.2'
status: prototype_reviewed_for_encoding
updated: '2026-12-02'
scope: 展示多系列图中颜色、线型和标记的冗余编码；不表达科研数据
source: 工作站原创建议色值，详见 ../../01_Design_System/series_palette_6.json
---

# 六色离散系列色板预览

颜色和线型清单来自[色板 JSON](../../01_Design_System/series_palette_6.json)。此预览只展示离散类别编码，不是模拟结果或实验数据。

- [彩色预览 SVG](preview.svg) · [PNG](preview.png)
- [灰度预览 PNG](preview_grayscale.png)：由彩色 PNG 进行基础亮度灰度转换，用于查看类别是否仍有线型和标记可辨差异；不是印刷打样或无障碍认证。
- [可复现生成脚本](render_preview.py)：Python 3、Matplotlib、Pillow；默认从工作站设计系统 JSON 读取配置。脚本不绑定本机解释器路径。

## 复核结论与限制

- 脚本运行时检查了颜色、线型和标记各 6 项唯一；样例视觉上同时使用颜色、线型与标记，不以颜色作为唯一编码。
- 在本机隔离环境 Matplotlib 3.11.1 中生成彩色 SVG、PNG 及基础灰度预览；彩色及灰度预览已目视检查；灰度图中各项仍可通过不同线型和标记区分。该检查只覆盖这张预览。
- 这次没有运行色觉差异模拟、跨软件对比或打印打样。因此色板仍是原型，不保证适用于所有背景、尺寸、色觉条件、投稿或机构规范。
- 颜色的语义由每个项目自行定义；不得将蓝/橙等类别含义默认解释为参照/处理组或任何科学结论。
