# WPS Spreadsheet (ET/表格) Operations

Detailed guide for WPS Excel component operations.

## Component Info

- **Component**: `et`
- **ProgID**: `Ket.Application`
- **File Types**: .xlsx, .xls, .csv

## Opening Workbooks

### Open Existing Workbook

```
Tool: open_document
Parameters:
  file_path: Absolute path to workbook
  component: "et"
```

Example:
```json
{
  "file_path": "C:\\Users\\name\\Documents\\data.xlsx",
  "component": "et"
}
```

### Create New Workbook

```
Tool: create_document
Parameters:
  component: "et"
```

## Cell Operations

### Read Cell Data

```
Tool: read_table_data
Parameters:
  session_id: Workbook session ID
  range: Range specification
    - sheet: Sheet name or index
    - cells: Cell range (e.g., "A1:C10")
```

Example - Read from Sheet1:
```json
{
  "session_id": "abc123",
  "range": {
    "sheet": "Sheet1",
    "cells": "A1:C10"
  }
}
```

Returns 2D array of values.

### Write Cell Data

```
Tool: write_table_data
Parameters:
  session_id: Workbook session ID
  data: 2D array of values
  range: Target range
    - sheet: Sheet name
    - cells: Starting cell or range
```

Example:
```json
{
  "session_id": "abc123",
  "data": [
    ["Name", "Age", "City"],
    ["张三", 25, "北京"],
    ["李四", 30, "上海"]
  ],
  "range": {
    "sheet": "Sheet1",
    "cells": "A1"
  }
}
```

## Formula Operations via VBA

Use `execute_macro` for formulas:

### Common Formulas

```vba
' SUM formula
Range("A10").Formula = "=SUM(A1:A9)"

' AVERAGE formula
Range("B10").Formula = "=AVERAGE(B1:B9)"

' MAX/MIN
Range("C10").Formula = "=MAX(C1:C9)"

' COUNT
Range("D10").Formula = "=COUNT(D1:D9)"

' COUNTIF
Range("E10").Formula = "=COUNTIF(A1:A9,">50")"

' VLOOKUP
Range("F10").Formula = "=VLOOKUP(E1,A:B,2,0)"
```

### Batch Formula Fill

```vba
' Fill formula down column
Range("D1:D10").Formula = "=A1+B1+C1"
```

## Chart Operations

### Insert Chart

```
Tool: insert_chart
Parameters:
  session_id: Workbook session ID
  type: Chart type
  data_range: Data specification
    - sheet: Sheet name
    - cells: Data range
```

Example:
```json
{
  "session_id": "abc123",
  "type": "column",
  "data_range": {
    "sheet": "Sheet1",
    "cells": "A1:C10"
  }
}
```

### Chart Types

| Type | Description |
|------|-------------|
| column | Vertical bars |
| bar | Horizontal bars |
| line | Line chart |
| pie | Pie chart |
| scatter | XY scatter |
| area | Area chart |

### Create Chart via VBA

```vba
Charts.Add
ActiveChart.ChartType = 51  ' xlColumnClustered
ActiveChart.SetSourceData Source:=Range("A1:C10")
ActiveChart.Location Where:=1, Name:="Sheet1"  ' xlLocationAsObject
```

## Worksheet Operations via VBA

### Add Worksheet

```vba
' Add at end
Sheets.Add After:=Sheets(Sheets.Count)

' Add at beginning
Sheets.Add Before:=Sheets(1)
```

### Delete Worksheet

```vba
Sheets("Sheet3").Delete
```

### Rename Worksheet

```vba
ActiveSheet.Name = "Data Summary"
```

## Formatting via VBA

### Cell Formatting

```vba
' Number formats
Range("B1:B10").NumberFormat = "0.00"
Range("C1:C10").NumberFormat = "0.00%"
Range("D1:D10").NumberFormat = "yyyy-mm-dd"

' Font
Range("A1").Font.Name = "宋体"
Range("A1").Font.Size = 12
Range("A1").Font.Bold = True

' Background color
Range("A1").Interior.Color = RGB(255, 200, 200)

' Borders
Range("A1:C10").Borders.LineStyle = 1
```

### Merge Cells

```vba
Range("A1:C1").Merge
```

## Saving Workbooks

```
Tool: save_document
Parameters:
  session_id: Workbook session ID
  output_path: Optional save path
  format: Optional format
```

### Format Codes

| Format | Code | Extension |
|--------|------|-----------|
| xlsx | 51 | .xlsx |
| xls | 43 | .xls |
| csv | 6 | .csv |
| pdf | 57 | .pdf |

Example - Save as CSV:
```json
{
  "session_id": "abc123",
  "output_path": "C:\\output\\data.csv",
  "format": "csv"
}
```

Note: CSV only saves the active sheet.

## Common Workflows

### Create Data Workbook

1. `create_document(component="et")`
2. `write_table_data(...)` - Add data
3. `execute_macro(...)` - Add formulas
4. `insert_chart(...)` - Add visualization
5. `save_document(...)`
6. `close_document(...)`

### Analyze Existing Data

1. `open_document(file_path="...")`
2. `read_table_data(...)` - Get data
3. `execute_macro(...)` - Calculate statistics
4. `save_document(...)`
5. `close_document(...)`