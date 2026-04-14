# WPS MCP Server

MCP Server for WPS Office 自动化，让 AI 智能体通过模型上下文协议（MCP）控制本地 WPS Office。

## 功能特性

- **文档操作**：打开、读取、写入、保存、关闭文档
- **多组件支持**：支持 WPS 文字（wps）、WPS 表格（et）、WPS 演示（wpp）
- **表格操作**：插入表格、读取/写入表格数据
- **图表创建**：在 Excel 表格中创建图表
- **幻灯片操作**：插入幻灯片、读取/写入幻灯片内容
- **宏执行**：执行 VBA 宏命令
- **技能系统**：根据工具使用自动生成技能
- **自检系统**：内置验证与自动修正功能
- **LaTeX转换**：将文档中的 LaTeX 公式转换为 MathType 公式

## 安装

### 系统要求

- Python 3.10+
- Windows 10/11
- WPS Office 已安装
- Claude Code CLI 已安装

### 通过 PowerShell 安装

```powershell
.\wps-mcp-server-install.ps1
```

或手动安装：

```powershell
pip install -e .
claude mcp add wps -- python -m wps_mcp_server --wps-root="C:\Program Files\Kingsoft\WPS Office"
```

## 可用工具

| 工具 | 描述 |
|------|------|
| `detect_wps_environment` | 检测 WPS 安装信息 |
| `read_wps_skill` | 读取技能文件 |
| `generate_skill` | 生成自定义技能 |
| `open_document` | 打开已有文档 |
| `create_document` | 创建新文档 |
| `read_document_content` | 读取文档内容 |
| `write_document_content` | 写入文档内容 |
| `save_document` | 保存文档 |
| `close_document` | 关闭文档 |
| `insert_table` | 插入表格 |
| `read_table_data` | 读取表格数据 |
| `write_table_data` | 写入表格数据 |
| `insert_chart` | 插入图表 |
| `insert_slide` | 插入幻灯片 |
| `read_slide_content` | 读取幻灯片内容 |
| `write_slide_content` | 写入幻灯片内容 |
| `execute_macro` | 执行 VBA 宏 |

## 组件选择

| 文件类型 | 组件 |
|-----------|------|
| .docx, .doc, .txt, .rtf | wps（文字） |
| .xlsx, .xls, .csv | et（表格） |
| .pptx, .ppt | wpp（演示） |

## 快速开始

1. 检测 WPS 环境：
```
detect_wps_environment()
```

2. 打开文档：
```
open_document(file_path="C:\文档\报告.docx", component="wps")
```

3. 读取内容：
```
read_document_content(session_id="<session_id>")
```

4. 写入内容：
```
write_document_content(session_id="<session_id>", content="新文本")
```

5. 保存并关闭：
```
save_document(session_id="<session_id>", output_path="C:\文档\输出.docx")
close_document(session_id="<session_id>")
```

## LaTeX 公式转换

将文档中的 LaTeX 公式转换为 MathType 数学公式对象：

```bash
# 扫描文档中的 LaTeX 公式
python latex_to_mathtype.py --scan

# 转换所有公式
python latex_to_mathtype.py --convert
```

支持的 LaTeX 格式：

| 格式 | 类型 | 示例 |
|------|------|------|
| `$...$` | 行内公式 | `$N$`, `$x_{ij}$` |
| `$$...$$` | 独立公式 | `$$X=\sum_{i=1}^{n} x_i$$` |
| 跨多行 | 矩阵 | `\begin{bmatrix}...\end{bmatrix}` |

## 项目结构

```
wps-mcp-server/
├── src/wps_mcp_server/
│   ├── main.py              # 入口文件
│   ├── server.py            # MCP Server 核心
│   ├── config.py            # 配置管理
│   ├── tools/
│   │   └ catalog.py         # 工具注册
│   ├── session/
│   │   ├── com_bridge.py    # COM 接口
│   │   ├── document_session.py
│   │   └ manager.py         # 会话管理
│   ├── wpsenv/
│   │   ├── discovery.py     # WPS 检测
│   │   └ version.py         # 版本信息
│   ├── skills/
│   │   ├── loader.py        # 技能加载
│   │   ├── generator.py     # 技能生成
│   │   └ templates/         # 技能模板
│   ├── selftest/
│   │   ├── validator.py     # 验证器
│   │   ├── fixer.py         # 自动修正
│   │   ├── rollback.py      # 回滚
│   │   └ reporter.py        # 报告生成
│   │   └ checkpoints/       # 检查点定义
│   └ docs/
│       └ catalog.py         # 文档目录
├── wps/skills/              # 技能文件
│   ├── wps/                 # WPS 基础技能
│   └ latex/                 # LaTeX 转换技能
├── tests/                   # 测试文件
├── pyproject.toml
├── requirements.txt
├── wps-mcp-server-install.ps1
└ wps-mcp-server-uninstall.ps1
└── README.md
```

## 自检系统

项目内置自检系统用于验证：

```bash
# 运行所有阶段
python -m wps_mcp_server.selftest --phase=all

# 运行特定阶段
python -m wps_mcp_server.selftest --phase=1

# 生成报告
python -m wps_mcp_server.selftest --report
```

## 配置选项

| 选项 | 描述 | 默认值 |
|--------|-------------|-------------|
| `--wps-root` | WPS 安装路径 | 自动检测 |
| `--display-mode` | 窗口可见性 | visible |
| `--skill-dir` | 技能目录 | `<wps-root>/Tools/wps-skills` |
| `--auto-skill` | 自动技能生成 | true |
| `--log-level` | 日志级别 | info |

## 卸载

```powershell
.\wps-mcp-server-uninstall.ps1
```

## 许可证

MIT License

