# WPS Document (文字) Operations

Detailed guide for WPS Word component operations.

## Component Info

- **Component**: `wps`
- **ProgID**: `KWps.Application`
- **File Types**: .docx, .doc, .txt, .rtf, .html

## Opening Documents

### Open Existing Document

```
Tool: open_document
Parameters:
  file_path: Absolute path to document
  component: "wps" (optional, auto-detected)
```

Example:
```json
{
  "file_path": "C:\\Users\\name\\Documents\\report.docx"
}
```

### Create New Document

```
Tool: create_document
Parameters:
  component: "wps"
  template: Optional template path
```

## Reading Content

```
Tool: read_document_content
Parameters:
  session_id: Document session ID
  range: Optional range specification
    - start: Character position start
    - end: Character position end
```

Example - Read full document:
```json
{
  "session_id": "abc123"
}
```

Example - Read range:
```json
{
  "session_id": "abc123",
  "range": {"start": 0, "end": 1000}
}
```

## Writing Content

```
Tool: write_document_content
Parameters:
  session_id: Document session ID
  content: Text to write
  position: Optional position
    - type: "append" | "insert" | "replace"
    - index: Position (for insert/replace)
```

Example - Append text:
```json
{
  "session_id": "abc123",
  "content": "Additional paragraph text.",
  "position": {"type": "append"}
}
```

## Inserting Elements

### Insert Table

```
Tool: insert_table
Parameters:
  session_id: Document session ID
  rows: Number of rows
  cols: Number of columns
```

Example:
```json
{
  "session_id": "abc123",
  "rows": 5,
  "cols": 3
}
```

### Read Table Data

```
Tool: read_table_data
Parameters:
  session_id: Document session ID
  table_index: Table number (1-based)
```

Returns 2D array of cell contents.

### Write Table Data

```
Tool: write_table_data
Parameters:
  session_id: Document session ID
  table_index: Table number
  data: 2D array of values
```

Example:
```json
{
  "session_id": "abc123",
  "table_index": 1,
  "data": [
    ["Header 1", "Header 2", "Header 3"],
    ["Row 1", "Value", "Data"]
  ]
}
```

## Formatting via VBA

Use `execute_macro` for complex formatting:

### Font Formatting

```vba
' Set font properties
Selection.Font.Name = "宋体"
Selection.Font.Size = 14
Selection.Font.Bold = True
Selection.Font.Color = RGB(0, 0, 255)
```

### Paragraph Formatting

```vba
' Alignment: 0=left, 1=center, 2=right
Selection.ParagraphFormat.Alignment = 1
Selection.ParagraphFormat.LineSpacing = 1.5
Selection.ParagraphFormat.SpaceAfter = 12
```

### Apply Styles

```vba
' Apply heading style
Selection.Style = ActiveDocument.Styles("标题 1")
```

### Find and Replace

```vba
With Selection.Find
    .Text = "old_text"
    .Replacement.Text = "new_text"
    .Execute Replace:=2  ' 2 = replace all
End With
```

### Insert Image

```vba
Selection.InlineShapes.AddPicture "C:\\path\\image.png"
```

### Insert Hyperlink

```vba
ActiveDocument.Hyperlinks.Add Selection.Range, "https://example.com"
```

## Headers and Footers

```vba
' Set header
ActiveDocument.Sections(1).Headers(1).Range.Text = "Document Title"

' Add page numbers to footer
ActiveDocument.Sections(1).Footers(1).PageNumbers.Add
```

## Table of Contents

```vba
' Insert TOC at cursor
ActiveDocument.TablesOfContents.Add Selection.Range
```

## Saving Documents

```
Tool: save_document
Parameters:
  session_id: Document session ID
  output_path: Optional save path
  format: Optional format code
```

### Format Codes

| Format | Code | Extension |
|--------|------|-----------|
| docx | 16 | .docx |
| doc | 0 | .doc |
| pdf | 17 | .pdf |
| txt | 7 | .txt |
| html | 8 | .html |
| rtf | 6 | .rtf |

Example - Save as PDF:
```json
{
  "session_id": "abc123",
  "output_path": "C:\\output\\report.pdf",
  "format": "pdf"
}
```

## Closing

```
Tool: close_document
Parameters:
  session_id: Document session ID
  save: Save before closing (default false)
```

## Common Workflows

### Create Document with Formatting

1. `create_document(component="wps")`
2. `write_document_content(...)` - Add content
3. `execute_macro(...)` - Apply formatting
4. `save_document(...)`
5. `close_document(...)`

### Edit Existing Document

1. `open_document(file_path="...")`
2. `read_document_content(...)` - Check current content
3. `execute_macro(...)` - Find/replace or modify
4. `save_document(...)`
5. `close_document(...)`