# 科研成果制作

当用户在聊天中要求制作科研图、汇报 PPT 或海报时，按 [聊天生成指南](04_Toolkit/RESEARCH_WORKBENCH.md) 交付本机文件。优先复用已有任务 JSON 和用户指定样式。按 [项目总指令](PROJECT_INSTRUCTIONS.md) 保留原始输入、来源、单位和待确认项。

先准备任务文件，再调用 `04_Toolkit/research_workbench.py`。使用新的交付目录，读取生成报告并核对版面后，把可编辑成果和 `task.json` 链接发回聊天。当前 Windows 工作区如有 `.local_validation/workbench-env/Scripts/python.exe`，直接使用该解释器。
