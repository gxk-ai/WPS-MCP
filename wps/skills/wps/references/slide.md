# WPS Presentation (WPP/演示) Operations

Detailed guide for WPS PowerPoint component operations.

## Component Info

- **Component**: `wpp`
- **ProgID**: `KWpp.Application`
- **File Types**: .pptx, .ppt

## Opening Presentations

### Open Existing Presentation

```
Tool: open_document
Parameters:
  file_path: Absolute path to presentation
  component: "wpp"
```

Example:
```json
{
  "file_path": "C:\\Users\\name\\Documents\\slides.pptx",
  "component": "wpp"
}
```

### Create New Presentation

```
Tool: create_document
Parameters:
  component: "wpp"
```

## Slide Operations

### Insert Slide

```
Tool: insert_slide
Parameters:
  session_id: Presentation session ID
  layout: Slide layout type
  position: Optional insertion position (default: end)
```

Example - Add title slide:
```json
{
  "session_id": "abc123",
  "layout": "title"
}
```

Example - Insert at position 3:
```json
{
  "session_id": "abc123",
  "layout": "content",
  "position": 3
}
```

### Layout Types

| Layout | Description |
|--------|-------------|
| blank | Empty slide |
| title | Title + subtitle |
| content | Title + body area |
| two_content | Title + two columns |
| section_header | Section divider |
| title_only | Title only |

### Read Slide Content

```
Tool: read_slide_content
Parameters:
  session_id: Presentation session ID
  slide_index: Slide number (1-based)
```

Returns list of shapes with text content.

### Write Slide Content

```
Tool: write_slide_content
Parameters:
  session_id: Presentation session ID
  slide_index: Slide number
  content: Content object
    - text: Replace existing text
    - add_text: Add new text box
```

Example - Set title:
```json
{
  "session_id": "abc123",
  "slide_index": 1,
  "content": {
    "title": "My Presentation",
    "body": "This is the first slide content."
  }
}
```

Example - Add text box:
```json
{
  "session_id": "abc123",
  "slide_index": 2,
  "content": {
    "add_text": "Additional notes",
    "left": 200,
    "top": 300,
    "width": 400,
    "height": 100
  }
}
```

## Shape Operations via VBA

### Insert Text Box

```vba
' Add text box (1=horizontal)
ActivePresentation.Slides(1).Shapes.AddTextbox 1, 100, 100, 400, 50

' Set text
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Text = "Text content"
```

### Insert Image

```vba
' Add picture
ActivePresentation.Slides(1).Shapes.AddPicture "C:\\path\\image.png", 0, 1, 100, 100, 300, 200
' Parameters: path, link, save_with_doc, left, top, width, height
```

### Insert Shape

```vba
' Add rectangle
ActivePresentation.Slides(1).Shapes.AddShape 1, 100, 100, 200, 150

' Shape types: 1=rectangle, 5=oval, 9=triangle, 28=arrow

' Set fill color
ActivePresentation.Slides(1).Shapes(1).Fill.ForeColor.RGB = RGB(255, 100, 100)
```

## Text Formatting via VBA

### Font Properties

```vba
' Set font
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Font.Name = "微软雅黑"
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Font.Size = 24
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Font.Bold = True

' Set color
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.Font.Color.RGB = RGB(0, 0, 128)
```

### Alignment

```vba
' 0=left, 1=center, 2=right
ActivePresentation.Slides(1).Shapes(1).TextFrame.TextRange.ParagraphFormat.Alignment = 1
```

## Slide Management via VBA

### Delete Slide

```vba
ActivePresentation.Slides(3).Delete
```

### Copy Slide

```vba
ActivePresentation.Slides(1).Copy
ActivePresentation.Slides.Paste 3
```

### Move Slide

```vba
ActivePresentation.Slides(5).MoveTo 2
```

## Animation via VBA

### Add Animation

```vba
' Animation types: 1=fade, 5=fly, 10=box, 16=blinds
ActivePresentation.Slides(1).Shapes(1).AnimationSettings.EntryEffect = 5
```

### Animation Types

| Code | Animation |
|------|-----------|
| 1 | Fade |
| 5 | Fly in |
| 10 | Box unfold |
| 16 | Blinds |
| 22 | Random lines |

## Slide Transitions

```vba
' Set auto-advance
ActivePresentation.SlideShowSettings.AdvanceMode = 2
ActivePresentation.Slides(1).SlideShowTransition.AdvanceOnTime = True
ActivePresentation.Slides(1).SlideShowTransition.AdvanceTime = 5  ' seconds
```

## Saving Presentations

```
Tool: save_document
Parameters:
  session_id: Presentation session ID
  output_path: Optional save path
  format: Optional format
```

### Format Codes

| Format | Code | Extension |
|--------|------|-----------|
| pptx | 24 | .pptx |
| ppt | 1 | .ppt |
| pdf | 32 | .pdf |

### Export as Images via VBA

```vba
ActivePresentation.Export "C:\\output\\slides", "PNG"
```

## Common Workflows

### Create Basic Presentation

1. `create_document(component="wpp")`
2. `insert_slide(layout="title")` - Title slide
3. `write_slide_content(...)` - Set title/subtitle
4. `insert_slide(layout="content")` - Content slides
5. `write_slide_content(...)` - Add content
6. `save_document(...)`
7. `close_document(...)`

### Modify Existing Presentation

1. `open_document(file_path="...")`
2. `read_slide_content(slide_index=1)` - Check existing
3. `write_slide_content(...)` - Modify
4. `insert_slide(...)` - Add more slides
5. `save_document(...)`
6. `close_document(...)`