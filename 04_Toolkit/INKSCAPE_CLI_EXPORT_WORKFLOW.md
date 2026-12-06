---
title: SVG 使用 Inkscape CLI 导出工作流
version: '0.10'
updated: '2026-12-06'
status: documented_cli_protocol_batch_script_modified_unverified
scope: 将已完成的 SVG 直接导出为 PDF 与 PNG；不覆盖源 SVG，不替代工作站样式审计或 GUI 往返
source: Inkscape 1.4.4 x64 本机运行记录及 DEMO-003 / 多面板样本复核
---

# SVG 使用 Inkscape CLI 导出工作流 v0.10

## 适用范围

此流程适用于已有 SVG 的直接格式转换。它不负责创建或修改科学图，不代替案例生成器、工作站样式配置、碰撞/字体审计或 GUI 编辑性验收。使用前先按[科研绘图规范](../SCIENTIFIC_FIGURE_STANDARD.md)和目标期刊/机构要求确认尺寸、字体、页面框与位图分辨率。

Windows x64 下已用 Inkscape 1.4.4 x64 `inkscape.com` 实测下列 PDF 与 PNG 命令。Inkscape 官方[Windows 下载页](https://inkscape.org/release/1.4.4/windows/)列有对应发行包；便携版安装位置是本机配置，不能由仓库或清单包推断，也不会随 ZIP 自动传到其他电脑。macOS、Linux 和其他 Inkscape 版本没有在本记录中实测；这些环境应单独记录命令、版本和输出证据。

Windows 命令解析应核对可执行文件的实际路径。`Get-Command inkscape` 可能返回应用商店包装器，而不是控制台程序；本机该包装器的 `--version` 返回“Access is denied”。本机从 Inkscape 官方 1.4.4 x64 归档解出的两个 `inkscape.com` 均返回版本 `1.4.4 (dcaf3e7, 2026-05-05)`、退出码 0。遇到包装器拒绝访问时，直接将 `$inkscape` 设为官方归档解压目录下的 `inkscape\bin\inkscape.com`，再核对 `--version` 和 `$LASTEXITCODE`；不要假定 `inkscape` 别名、PATH 或 GUI 启动器可替代该控制台入口。

## 操作步骤

1. 选择 SVG 源文件与一个新的输出目录。只读保留源 SVG，不要将输出写回源文件目录中同名文件。
2. 记录 Inkscape 版本、源文件 SHA-256 与目标输出设置。Windows PowerShell 示例：

```powershell
$inkscape = 'C:\path\to\Inkscape\bin\inkscape.com'
$svg = 'C:\project\figure.svg'
$outDir = 'C:\project\exports'
New-Item -ItemType Directory -Path $outDir -Force | Out-Null
& $inkscape --version
Get-FileHash -LiteralPath $svg -Algorithm SHA256
```

如果默认 Inkscape 用户配置目录不可写，可在启动前将配置目录指向一个可写位置。以下设置仅作用于当前 PowerShell 会话及其启动的 Inkscape 进程：

```powershell
$env:INKSCAPE_PROFILE_DIR = Join-Path $env:TEMP 'InkscapeProfile'
New-Item -ItemType Directory -Path $env:INKSCAPE_PROFILE_DIR -Force | Out-Null
& $inkscape --user-data-directory
```

本机 Inkscape 1.4.4 x64 已验证查询返回该隔离目录，PNG 导出成功且未再出现原用户配置目录写入警告。Fontconfig 默认配置和 GTK 最近文件写入警告仍然出现；此设置不证明字体外观、跨机器兼容性或 GUI 往返已通过。若警告仍出现，应保留在运行记录中。

3. 分别导出 PDF 和 300 dpi PNG。PNG 分辨率应按最终物理尺寸及目标要求设定，不要把示例 300 dpi 当作通用投稿规定。

```powershell
$pdf = Join-Path $outDir 'figure.pdf'
$png = Join-Path $outDir 'figure.png'
& $inkscape $svg --export-type=pdf --export-filename=$pdf
if ($LASTEXITCODE -ne 0) { throw 'Inkscape PDF export failed' }
& $inkscape $svg --export-type=png --export-dpi=300 --export-filename=$png
if ($LASTEXITCODE -ne 0) { throw 'Inkscape PNG export failed' }
Get-Item -LiteralPath $pdf, $png | Select-Object FullName, Length
Get-FileHash -LiteralPath $pdf, $png -Algorithm SHA256
```

4. 打开或渲染输出进行结果检查。PDF 核对页数、页面矩形和可提取文字；PNG 核对像素尺寸、DPI 元数据、文字与图形是否裁切，以及最终尺寸下的可读性。存在基线时，应按目标比较 PDF 文本/页面、PNG 像素或其他适用指标，并记录字节摘要是否一致。
5. 将源摘要、命令、软件版本、退出码、输出摘要、视觉检查与未解决警告写入该案例的复现记录。

## 批量导出

可复用脚本 [`export_svgs_with_inkscape.py`](export_svgs_with_inkscape.py) 处理输入目录顶层的 SVG，将每个文件导出为 PDF 和 PNG，并生成 `batch_export_report.json`。脚本不会递归，不运行样式、文字碰撞或字体审计，也不覆盖已有输出目录。输出目录必须是新路径；PNG DPI 默认为 300，可按目标要求调整。创建输出目录前会拒绝在大小写不敏感的路径语义下重名的 PDF/PNG 输出，避免 `plot.svg` 与 `Plot.svg` 等输入在 Windows 上互相覆盖。

从工作站根目录运行示例：

```powershell
python -X utf8 04_Toolkit/export_svgs_with_inkscape.py `
  --inkscape 'C:\path\to\Inkscape\bin\inkscape.com' `
  --input-dir 'C:\project\svg' `
  --output-dir 'C:\project\exports-2026-12-05' `
  --png-dpi 300
```

JSON 为每个输入记录源文件摘要、PDF/PNG 各自的命令、退出码、输出摘要、标准输出/错误、状态与错误详情，并记录 Inkscape 版本及 Python/平台信息。每个格式独立导出；一种失败不会抹去另一种成功的结果。单文件状态为 `passed`、`partial` 或 `failed`；进程以非零码退出时仍会保留 JSON 报告并返回错误码。`passed` 仅表示命令返回 0、输出文件存在且摘要已计算，不表示页面框、图面或科学内容通过。

2026-12-05 已用固定多面板 v0.6 样本实际运行批量脚本，记录及结果见[批量导出检查记录](../02_Templates/figures/multipanel_lines/GUI_VALIDATION_v0.6/cli_batch_export_v0.2/BATCH_EXPORT_VALIDATION_v0.1.md)和[机器报告](../02_Templates/figures/multipanel_lines/GUI_VALIDATION_v0.6/cli_batch_export_v0.2/batch_export_report.json)。第一轮将 Inkscape 放在含中文的路径下，虽生成文件但 stderr 出现 Fontconfig 路径乱码及 GTK 最近文件写入警告；该轮保留在 `cli_batch_export_v0.1/`，不作为无警告运行。第二轮使用 ASCII 临时路径中的同一官方 Inkscape 1.4.4 x64 归档及隔离配置目录，2 个 SVG 的 PDF/PNG 命令均退出码 0，stderr 为空。两份 PDF 均为单页、页面框 425.197×385.512 pt，提取文本逐字节一致（181 字符）；两份 PNG 均为 1772×1606 px、约 300 dpi，摘要相同，已目视检查完整图面。PDF 文件摘要不同且创建时间元数据相差数秒，不宣称字节相同。以上只验证该输入目录的两张 SVG；不替代字体跨设备兼容、科学内容审查、样式审计或 GUI 往返验证。 v0.10 新增的输出文件名碰撞预检尚未执行样例验证；此前两张图的导出结果不覆盖这一新增分支。

2026-12-05 另对 GUI 保存后的 `figure_gui_roundtrip_v0.6.svg` 复跑同一批量脚本，记录见[当前 GUI 副本复核 v0.2](../02_Templates/figures/multipanel_lines/GUI_VALIDATION_v0.6/cli_batch_export_v0.3/BATCH_EXPORT_VALIDATION_v0.2.md)。源图和 GUI 副本的 PDF/PNG 均导出成功，但本轮 stderr 保留 Fontconfig 与 GTK 用户目录警告；PDF 文本差异限于预期的 `[GUI]` 标记，PNG RGB 差异限于标题区域。v0.8 段落所述“PDF 文本相同、PNG 摘要相同、stderr 为空”是 GUI 保存前历史输入的结果，不代表当前 GUI 副本。

## 结果判定边界

- CLI 退出码 0 只表示命令成功结束；仍须检查页面框、文字、尺寸和图像内容。
- PDF 字节摘要不同，不自动表示视觉或文本变化；应记录实际比较范围，不能宣称字节复现。
- CLI 导出不会执行外部 `workstation.py export/audit` 的样式配置和审计流程。
- CLI 导出也不证明 SVG 已在图形界面编辑、保存、关闭并重新打开；GUI 往返按[可编辑性验收流程](../02_Templates/figures/GUI_EDITABILITY_PROTOCOL.md)单独记录。
- Inkscape 运行时的字体、Fontconfig、用户配置目录或 GTK 警告应保留在复现记录中。警告存在时，不外推字体保真或跨设备兼容性。

## 已有本机实例

- [DEMO-003 双语装置图](../06_Deliverables/阶段08DEMO003_Inkscape_CLI导出回放_v0.1.md)：中英文 SVG 与归档基线逐字节相同；PNG 像素相同；PDF 页面框和提取文字相同但字节不同。
- [DEMO-003 案例核验器复核](../06_Deliverables/阶段08DEMO003_Inkscape_CLI核验器复核_v0.1.md)：CLI PNG 送入案例现有核验器后通过；该核验器读取归档 QA JSON，没有重新运行外部样式审计。
- [多面板样本](../06_Deliverables/阶段03多面板Inkscape_CLI导出复核_v0.1.md)：PDF/PNG 导出命令成功；字体与用户配置目录警告仍待跨环境核验。
- [多面板便携版 CLI 样本](../06_Deliverables/阶段03多面板Inkscape_CLI便携版导出复核_v0.1.md)：从 Inkscape 官方 1.4.4 x64 7z 归档解压，在 Store CLI 返回拒绝访问的本机使用其中 `inkscape.com` 导出 PDF/PNG 成功；PDF 页框、32 个源文本节点及 PNG 尺寸经过检查。Fontconfig 与 GTK 警告仍在，范围仅为此主机和单一样本。
