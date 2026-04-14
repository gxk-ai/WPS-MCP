---
name: latex-to-mathtype
description: Convert LaTeX formulas to MathType equations in WPS documents. Use this skill when user wants to convert $...$ or $$...$$ LaTeX formulas to editable MathType equation objects.
---

# LaTeX to MathType Conversion Skill

Convert LaTeX formulas in WPS documents to MathType equation objects.

## Features

- Handles inline formulas (`$...$`)
- Handles display formulas (`$$...$$`)
- Handles **multi-paragraph formulas** (matrices spanning multiple lines)
- Precisely closes MathType window after each conversion
- Converts from back to front for stable positioning

## Available Scripts

| Script | Description |
|--------|-------------|
| `scripts/latex_to_mathtype.py` | Main converter with CLI and API |

## Quick Start

### Command Line Usage

```bash
# Scan for LaTeX formulas
python latex_to_mathtype.py --scan

# Convert all formulas
python latex_to_mathtype.py --convert
```

### Python API Usage

```python
from latex_to_mathtype import LaTeXToMathTypeConverter

converter = LaTeXToMathTypeConverter()

# Scan formulas
formulas = converter.scan()

# Convert all
converter.convert_all()
```

## LaTeX Formula Patterns

| Pattern | Type | Example |
|---------|------|---------|
| `$...$` | Inline | `$N$`, `$x_{ij}$` |
| `$$...$$` | Display | `$$X=\sum_{i=1}^{n} x_i$$` |
| Multi-paragraph | Matrix | See below |

### Multi-paragraph Formulas (Matrices)

Matrices that span multiple paragraphs:

```
$$X=\begin{bmatrix}
x_{11} & x_{12} & \cdots & x_{1N} \\
x_{21} & x_{22} & \cdots & x_{2N} \\
\vdots & \vdots & \ddots & \vdots \\
x_{n1} & x_{n2} & \cdots & x_{nN}
\end{bmatrix}$$
```

The converter automatically detects formulas where `$$` starts in one paragraph and ends in another.

## Conversion Workflow

1. **Find multi-paragraph formulas first** - They affect paragraph structure
2. **Find single-line formulas** - `$...$` and `$$...$$` in one paragraph
3. **Process from back to front** - Avoid position shifts
4. **For each formula**: clipboard → delete → insert OLE → activate → paste → close → center

## Key Implementation Details

### MathType Window Class

```python
MATHTYPE_CLASS = 'MainMTWin.DSMT7'  # MathType 7
```

Use `win32gui.FindWindow` to precisely close MathType, not Alt+F4.

### Closing MathType

```python
def close_mathtype(shell, timeout=3):
    windows = []
    def enum_callback(hwnd, _):
        if win32gui.GetClassName(hwnd) == MATHTYPE_CLASS:
            windows.append(hwnd)
        return True
    win32gui.EnumWindows(enum_callback, None)

    for hwnd in windows:
        win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
```

### Timing

| Step | Delay |
|------|-------|
| Clipboard (win32clipboard) | 0s (instant) |
| After Activate | 0.5s |
| After Paste | 0.3s |
| After Close | 0.1s |

## Requirements

- MathType installed (`Equation.DSMT4` registered)
- WPS document open (active document)
- `pywin32` package installed

## Error Handling

| Problem | Solution |
|---------|----------|
| Formula not found | May already be converted |
| Multi-para not detected | Check `$$` placement |
| MathType window not closing | Check window class name |
| Position shift | Process back to front |