"""
LaTeX to MathType Converter - Complete Version

Converts all LaTeX formulas in a WPS Word document to MathType objects.

Features:
1. Handles inline formulas ($...$) and display formulas ($$...$$)
2. Handles multi-paragraph formulas (like matrices spanning multiple paragraphs)
3. Precisely closes MathType window after each conversion
4. Converts from back to front for stable positioning

Usage:
    python latex_to_mathtype.py --scan     # Scan for formulas
    python latex_to_mathtype.py --convert  # Convert all formulas

Requirements:
    - WPS Office with MathType installed
    - pywin32 package
"""

import pythoncom
import win32com.client
import win32clipboard
import win32con
import win32gui
import time
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

# MathType window class name (for MathType 7)
MATHTYPE_CLASS = 'MainMTWin.DSMT7'


class LaTeXToMathTypeConverter:
    """Convert LaTeX formulas to MathType equation objects in WPS documents."""

    def __init__(self, session=None):
        if session:
            self.app = session.app
            self.doc = session.doc
        else:
            self.app = win32com.client.Dispatch('KWps.Application')
            self.doc = self.app.ActiveDocument

        self.shell = win32com.client.Dispatch("WScript.Shell")
        self.wdAlignParagraphCenter = 1

    def set_clipboard(self, text):
        """Set clipboard content."""
        win32clipboard.OpenClipboard()
        win32clipboard.EmptyClipboard()
        win32clipboard.SetClipboardData(win32con.CF_UNICODETEXT, text)
        win32clipboard.CloseClipboard()

    def close_mathtype(self, timeout=3):
        """Close all MathType windows."""
        windows = []
        def enum_callback(hwnd, _):
            if win32gui.GetClassName(hwnd) == MATHTYPE_CLASS:
                windows.append(hwnd)
            return True
        win32gui.EnumWindows(enum_callback, None)

        for hwnd in windows:
            try:
                win32gui.PostMessage(hwnd, win32con.WM_CLOSE, 0, 0)
            except:
                pass

        start = time.time()
        while time.time() - start < timeout:
            new_windows = []
            win32gui.EnumWindows(enum_callback, new_windows)
            if not new_windows:
                return True
            time.sleep(0.1)

        return True

    def find_single_line_formulas(self):
        """Find all single-line LaTeX formulas."""
        formulas = []

        for i in range(1, self.doc.Paragraphs.Count + 1):
            para = self.doc.Paragraphs.Item(i)
            text = para.Range.Text.replace('\r', '').replace('\x07', '').replace('\x01', '')
            para_start = para.Range.Start

            # Skip paragraphs that are part of multi-line formulas
            if text.startswith('$$') and '$$' not in text[2:]:
                continue
            if text.endswith('$') and len(text) > 1 and text[-2] != '$':
                continue

            # Find inline $...$
            for m in re.finditer(r'(?<!\$)\$(?!\$)([^\$]+?)\$(?!\$)', text):
                formulas.append({
                    'type': 'inline',
                    'para': i,
                    'para_start': para_start,
                    'match': m.group(0),
                    'latex': m.group(1),
                    'rel_start': m.start()
                })

            # Find display $$...$$ (single line)
            for m in re.finditer(r'\$\$([^\$]+?)\$\$', text, re.DOTALL):
                formulas.append({
                    'type': 'display',
                    'para': i,
                    'para_start': para_start,
                    'match': m.group(0),
                    'latex': m.group(1),
                    'rel_start': m.start()
                })

        return formulas

    def find_multi_line_formulas(self):
        """Find formulas that span multiple paragraphs (like matrices)."""
        formulas = []

        for i in range(1, self.doc.Paragraphs.Count + 1):
            para = self.doc.Paragraphs.Item(i)
            text = para.Range.Text.replace('\r', '')

            # Check if this paragraph starts $$ but doesn't close it
            if text.startswith('$$') and '$$' not in text[2:]:
                start_pos = para.Range.Start
                full_text = text[2:]

                # Find closing $$ in subsequent paragraphs
                for j in range(i + 1, self.doc.Paragraphs.Count + 1):
                    next_para = self.doc.Paragraphs.Item(j)
                    next_text = next_para.Range.Text.replace('\r', '')

                    if '$$' in next_text:
                        closing_pos = next_text.find('$$')
                        full_text += '\n' + next_text[:closing_pos]

                        end_para_obj = self.doc.Paragraphs.Item(j)
                        end_pos = end_para_obj.Range.Start + closing_pos + 2

                        formulas.append({
                            'type': 'multi_paragraph',
                            'start_para': i,
                            'end_para': j,
                            'start_pos': start_pos,
                            'end_pos': end_pos,
                            'latex': full_text.strip()
                        })
                        break
                    else:
                        full_text += '\n' + next_text

        return formulas

    def convert_single_formula(self, formula):
        """Convert a single-line formula."""
        para = self.doc.Paragraphs.Item(formula['para'])
        para_start = para.Range.Start
        formula_match = formula['match']

        current_text = para.Range.Text.replace('\r', '').replace('\x07', '').replace('\x01', '')

        match_pos = current_text.find(formula_match)
        if match_pos < 0:
            return False, "formula_not_found"

        abs_start = para_start + match_pos
        abs_end = para_start + match_pos + len(formula_match)
        latex = formula['latex']

        try:
            self.close_mathtype(timeout=1)
            self.set_clipboard(latex)

            rng = self.doc.Range(abs_start, abs_end)
            rng.Select()
            time.sleep(0.1)
            self.app.Selection.Delete()
            time.sleep(0.1)

            shape = self.app.Selection.InlineShapes.AddOLEObject(ClassType='Equation.DSMT4')
            time.sleep(0.1)

            ole = shape.OLEFormat
            ole.Activate()
            time.sleep(0.5)

            self.shell.SendKeys("^v", True)
            time.sleep(0.3)

            self.close_mathtype(timeout=3)

            if formula['type'] == 'display':
                try:
                    shape.Select()
                    self.app.Selection.ParagraphFormat.Alignment = 1
                except:
                    pass

            return True, "OK"

        except Exception as e:
            self.close_mathtype()
            return False, str(e)

    def convert_multi_line_formula(self, formula):
        """Convert a multi-paragraph formula."""
        start_pos = formula['start_pos']
        end_pos = formula['end_pos']
        latex = formula['latex']

        try:
            self.close_mathtype(timeout=1)
            self.set_clipboard(latex)

            rng = self.doc.Range(start_pos, end_pos)
            rng.Select()
            time.sleep(0.1)

            self.app.Selection.Delete()
            time.sleep(0.1)

            shape = self.app.Selection.InlineShapes.AddOLEObject(ClassType='Equation.DSMT4')
            time.sleep(0.1)

            ole = shape.OLEFormat
            ole.Activate()
            time.sleep(0.6)

            self.shell.SendKeys("^v", True)
            time.sleep(0.4)

            self.close_mathtype(timeout=4)

            try:
                shape.Select()
                self.app.Selection.ParagraphFormat.Alignment = 1
            except:
                pass

            return True, "OK"

        except Exception as e:
            self.close_mathtype()
            return False, str(e)

    def scan(self):
        """Scan for all LaTeX formulas."""
        multi = self.find_multi_line_formulas()
        single = self.find_single_line_formulas()
        return multi + single

    def convert_all(self):
        """Convert all LaTeX formulas in the document."""
        pythoncom.CoInitialize()

        try:
            print("=" * 60)
            print("LaTeX to MathType Converter")
            print("=" * 60)
            print(f"Document: {self.doc.Name}")
            print(f"Current MathType objects: {self.doc.InlineShapes.Count}")
            print()

            # Find multi-paragraph formulas first
            multi_formulas = self.find_multi_line_formulas()
            print(f"Multi-paragraph formulas: {len(multi_formulas)}")
            for idx, f in enumerate(multi_formulas):
                short = f['latex'][:40] + '...' if len(f['latex']) > 40 else f['latex']
                print(f"  [{idx+1}] Para {f['start_para']}-{f['end_para']}: {short}")

            # Find single-line formulas
            single_formulas = self.find_single_line_formulas()
            single_formulas.sort(key=lambda x: (x['para'], x['rel_start']), reverse=True)

            print(f"Single-line formulas: {len(single_formulas)}")
            for idx, f in enumerate(single_formulas[:10]):
                short = f['latex'][:40] + '...' if len(f['latex']) > 40 else f['latex']
                print(f"  [{idx+1}] Para {f['para']}: {short}")
            if len(single_formulas) > 10:
                print(f"  ... and {len(single_formulas) - 10} more")

            print("-" * 60)

            total = len(multi_formulas) + len(single_formulas)
            if total == 0:
                print("No formulas found to convert.")
                return 0

            converted = 0
            failed = 0

            # Convert multi-paragraph formulas first
            for idx, f in enumerate(multi_formulas):
                print(f"\n[{idx+1}/{len(multi_formulas)}] Multi-para {f['start_para']}-{f['end_para']}:")
                print(f"  LaTeX: {f['latex'][:50]}...")

                success, msg = self.convert_multi_line_formula(f)

                if success:
                    converted += 1
                    print("  -> OK")
                else:
                    failed += 1
                    print(f"  -> FAILED: {msg}")

                time.sleep(0.5)

            # Re-scan single formulas after multi-para conversion
            single_formulas = self.find_single_line_formulas()
            single_formulas.sort(key=lambda x: (x['para'], x['rel_start']), reverse=True)

            # Convert single-line formulas
            for idx, f in enumerate(single_formulas):
                print(f"\n[{idx+1}/{len(single_formulas)}] Para {f['para']} [{f['type']}]:")
                print(f"  LaTeX: {f['latex']}")

                success, msg = self.convert_single_formula(f)

                if success:
                    converted += 1
                    print("  -> OK")
                else:
                    failed += 1
                    print(f"  -> FAILED: {msg}")

                time.sleep(0.5)

            print()
            print("=" * 60)
            print(f"Conversion complete: {converted} OK, {failed} failed")
            print(f"Final MathType objects: {self.doc.InlineShapes.Count}")
            print("=" * 60)

            return converted

        except Exception as e:
            print(f"Error: {e}")
            self.close_mathtype()
            return 0
        finally:
            pythoncom.CoUninitialize()


def main():
    import argparse

    parser = argparse.ArgumentParser(description='LaTeX to MathType Converter')
    parser.add_argument('--scan', action='store_true', help='Scan for LaTeX formulas')
    parser.add_argument('--convert', action='store_true', help='Convert all formulas')

    args = parser.parse_args()

    converter = LaTeXToMathTypeConverter()

    if args.scan:
        formulas = converter.scan()
        print(f"\nFound {len(formulas)} LaTeX formulas:")
        for i, f in enumerate(formulas):
            if f['type'] == 'multi_paragraph':
                print(f"  [{i+1}] Multi-para {f['start_para']}-{f['end_para']}: {f['latex'][:50]}...")
            else:
                print(f"  [{i+1}] Para {f['para']} ({f['type']}): {f['latex']}")

    elif args.convert:
        converter.convert_all()

    else:
        formulas = converter.scan()
        print(f"\nDocument status:")
        print(f"  Paragraphs: {converter.doc.Paragraphs.Count}")
        print(f"  MathType objects: {converter.doc.InlineShapes.Count}")
        print(f"  LaTeX formulas: {len(formulas)}")


if __name__ == '__main__':
    main()