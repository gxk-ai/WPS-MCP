"""
Convert LaTeX formulas to MathType equations in WPS documents.

Key: Paste LaTeX and IMMEDIATELY close MathType window.
"""

import re
import time
import pythoncom
import win32com.client
import win32clipboard
import win32con
import win32gui

pythoncom.CoInitialize()

try:
    app = win32com.client.Dispatch("KWps.Application")
    doc = app.ActiveDocument
    if doc is None:
        print("No active document!")
        exit(1)
    print(f"Document: {doc.Name}")
except Exception as e:
    print(f"Failed: {e}")
    exit(1)

shell = win32com.client.Dispatch("WScript.Shell")


def set_clipboard(text):
    win32clipboard.OpenClipboard()
    win32clipboard.EmptyClipboard()
    win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
    win32clipboard.CloseClipboard()


def close_mathtype_immediately():
    """Close MathType window immediately - try all methods."""
    # Method 1: Find by class name and send WM_CLOSE
    mt_hwnd = win32gui.FindWindow("DSMTWndClass", None)
    if mt_hwnd:
        win32gui.SendMessage(mt_hwnd, win32con.WM_CLOSE, 0, 0)
        return True

    # Method 2: Alt+F4
    shell.SendKeys("%{F4}", True)
    return True


def convert_formula(doc, latex, position):
    """Convert one LaTeX formula."""
    # Set clipboard BEFORE opening MathType
    set_clipboard(latex)

    # Select position
    doc.Range(position, position).Select()

    # Insert MathType OLE
    shape = doc.InlineShapes.AddOLEObject(ClassType='Equation.DSMT4')

    # Activate MathType - this opens the editor window
    shape.OLEFormat.Activate()

    # Wait briefly for window to appear
    time.sleep(0.3)

    # Paste LaTeX (Ctrl+V)
    shell.SendKeys("^v", True)

    # IMMEDIATELY close MathType window (no delay!)
    close_mathtype_immediately()
    time.sleep(0.1)

    # Ensure window is closed
    mt_hwnd = win32gui.FindWindow("DSMTWndClass", None)
    if mt_hwnd:
        win32gui.SendMessage(mt_hwnd, win32con.WM_CLOSE, 0, 0)

    return True


def find_formulas(doc):
    """Find all LaTeX formulas."""
    formulas = []
    content = doc.Content.Text

    # Display: $$...$$
    for m in re.finditer(r'\$\$(.*?)\$\$', content, re.DOTALL):
        formulas.append({'latex': m.group(1).strip(), 'start': m.start(), 'end': m.end(), 'type': 'display'})

    # Inline: $...$ (not $$)
    for m in re.finditer(r'(?<!\$)\$(?!\$)(.*?)\$(?!\$)', content, re.DOTALL):
        formulas.append({'latex': m.group(1).strip(), 'start': m.start(), 'end': m.end(), 'type': 'inline'})

    # Sort back to front
    formulas.sort(key=lambda x: x['start'], reverse=True)
    return formulas


def process(doc):
    formulas = find_formulas(doc)
    print(f"Found {len(formulas)} formulas")

    converted = 0
    for f in formulas:
        print(f"\n[{f['type']}] '{f['latex'][:50]}...'")

        try:
            # Delete original
            doc.Range(f['start'], f['end']).Delete()

            # Convert
            convert_formula(doc, f['latex'], f['start'])
            converted += 1
            print("  OK")

            time.sleep(0.3)
        except Exception as e:
            print(f"  FAIL: {e}")
            close_mathtype_immediately()

    print(f"\nConverted: {converted}/{len(formulas)}")
    return converted


# Close any existing MathType first
close_mathtype_immediately()

print("=" * 50)
print("LaTeX to MathType - Immediate Close")
print("=" * 50)

process(doc)

# Final cleanup
close_mathtype_immediately()

pythoncom.CoUninitialize()