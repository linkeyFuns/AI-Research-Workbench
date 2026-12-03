# Inkscape 导入与导出核验（v0.2）

日期：2026-12-03。软件：Inkscape 1.4.4；Windows x86_64。本记录只证明命令行导入/导出和文件可读性。

执行（工作站根目录）：

```powershell
& "C:/Users/15418/AppData/Local/Programs/Inkscape/PFiles64/Inkscape/bin/inkscape.exe" "02_Templates/figures/histogram/v0.2/example_output/figure.svg" --export-filename="02_Templates/figures/histogram/v0.2/example_output/inkscape_export/figure.pdf"
& "C:/Users/15418/AppData/Local/Programs/Inkscape/PFiles64/Inkscape/bin/inkscape.exe" "02_Templates/figures/histogram/v0.2/example_output/figure.svg" --export-filename="02_Templates/figures/histogram/v0.2/example_output/inkscape_export/figure.png" --export-width=1600
```

两条命令均生成产物。PyMuPDF 检出单页 PDF，页面 340.157 × 232.441 pt，文字提取包含标题、轴标签及两组系列名。SVG 含 17 个 `<text>` 节点；输出 PNG 已目视检查。`pdftotext` 因 MiKTeX 首次配置阻断，未用于结论。GUI 操作在该命令行记录形成时尚未执行；之后对单独的输出副本完成 GUI 往返检查，见[直方图 GUI 往返检查 v0.1](GUI_ROUNDTRIP_CHECK_v0.1.md)。本记录中的 CLI 导出检查结论保持原范围。
