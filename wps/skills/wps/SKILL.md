---
name: wps
description: Control WPS Office documents, spreadsheets, and presentations through MCP tools. Use this skill whenever the user mentions WPS, Kingsoft Office, working with .docx/.doc/.txt/.rtf files (WPS Word), .xlsx/.xls/.csv files (WPS Excel/ET), or .pptx/.ppt files (WPS PowerPoint/WPP). Also use when the user asks to create, edit, read, or save Office documents, work with tables/charts, create presentations/slides, or execute VBA macros in WPS - even if they don't explicitly mention 'WPS' or 'Office'.
---

# WPS Office MCP Skill

Control WPS Office (文字/表格/演示) through the Model Context Protocol.

## Quick Reference

| Component | ProgID | File Types |
|-----------|--------|------------|
| wps (文字) | KWps.Application | .docx, .doc, .txt, .rtf |
| et (表格) | Ket.Application | .xlsx, .xls, .csv |
| wpp (演示) | KWpp.Application | .pptx, .ppt |

## Default Workflow

1. **Detect environment**: `detect_wps_environment()` - Check WPS installation
2. **Load skill**: `read_wps_skill("default")` - Get guidance (optional)
3. **Open/Create**: `open_document()` or `create_document()` - Start session
4. **Operate**: Use appropriate tools based on component type
5. **Cleanup**: `save_document()` then `close_document()` - End session

## Available Tools

### Environment & Session
- `detect_wps_environment` - Detect WPS installation
- `read_wps_skill` - Read skill file
- `generate_skill` - Generate custom skill from usage
- `list_sessions` - List active document sessions

### Document Operations (All Components)
- `open_document` - Open existing file (auto-detects component)
- `create_document` - Create new document
- `read_document_content` - Read text content
- `write_document_content` - Write/append text
- `save_document` - Save to file (supports format conversion)
- `close_document` - Close session

### Table Operations (ET & WPS)
- `insert_table` - Insert table in WPS document
- `read_table_data` - Read cell data
- `write_table_data` - Write cell data

### Chart Operations (ET)
- `insert_chart` - Insert chart (column, line, pie, bar, scatter)

### Slide Operations (WPP)
- `insert_slide` - Add slide (blank, title, content, two_content)
- `read_slide_content` - Read slide text
- `write_slide_content` - Write slide text

### Macro Execution
- `execute_macro` - Run VBA macro code

## Component-Specific Guidance

For detailed operations, read the appropriate reference file:
- Document operations: `references/document.md`
- Spreadsheet operations: `references/table.md`
- Presentation operations: `references/slide.md`

## Session Management

Each open document creates a session with a unique `session_id`. Always:
- Track the session_id from `open_document` or `create_document`
- Pass session_id to all subsequent operations
- Close sessions when done to prevent resource leaks

Use `list_sessions()` to check for orphaned sessions.

## Error Handling

- If WPS not installed: `detect_wps_environment` returns `"status": "not_installed"`
- If file not found: Tool returns error with message
- If COM error: Often means WPS is busy or file locked - try again or restart WPS

## Format Codes

### WPS (Word)
| Format | Code | Extension |
|--------|------|-----------|
| docx | 16 | .docx |
| doc | 0 | .doc |
| pdf | 17 | .pdf |
| txt | 7 | .txt |

### ET (Excel)
| Format | Code | Extension |
|--------|------|-----------|
| xlsx | 51 | .xlsx |
| xls | 43 | .xls |
| csv | 6 | .csv |
| pdf | 57 | .pdf |

### WPP (PowerPoint)
| Format | Code | Extension |
|--------|------|-----------|
| pptx | 24 | .pptx |
| ppt | 1 | .ppt |
| pdf | 32 | .pdf |

## Common Patterns

### Create and Save Document
```
session = create_document(component="wps")
write_document_content(session_id, content="Hello World")
save_document(session_id, output_path="output.docx")
close_document(session_id)
```

### Read and Modify Spreadsheet
```
session = open_document(file_path="data.xlsx")
data = read_table_data(session_id, range={"cells": "A1:C10"})
# Modify data...
write_table_data(session_id, data=modified_data, range={"cells": "A1"})
save_document(session_id)
close_document(session_id)
```

### Create Presentation
```
session = create_document(component="wpp")
insert_slide(session_id, layout="title")
write_slide_content(session_id, slide_index=1, content={"title": "My Presentation"})
save_document(session_id, output_path="slides.pptx")
close_document(session_id)
```

## VBA Macro Examples

See `references/document.md` for more VBA examples:

```vba
' Set font
Selection.Font.Name = "宋体"
Selection.Font.Size = 12

' Insert formula (ET)
Range("A10").Formula = "=SUM(A1:A9)"

' Add slide text (WPP)
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Text = "Title"
```

## Important Notes

- WPS must be installed on Windows for COM operations to work
- Component auto-detection based on file extension
- Keep WPS visible during complex operations for debugging
- Close all sessions before exiting to prevent WPS process leaks