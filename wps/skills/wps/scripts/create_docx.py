"""
Create a simple Word document with specified content.

Usage:
    python create_docx.py --output path/to/output.docx --title "Title" --content "Content"
"""

import argparse
import sys
from pathlib import Path

try:
    import win32com.client
except ImportError:
    print("Error: pywin32 not installed. Run: pip install pywin32")
    sys.exit(1)


def create_document(output_path: str, title: str = "", content: str = "") -> bool:
    """Create a Word document with title and content."""
    try:
        app = win32com.client.Dispatch("KWps.Application")
        app.Visible = False

        doc = app.Documents.Add()

        # Add title if provided
        if title:
            selection = app.Selection
            selection.ParagraphFormat.Alignment = 1  # Center
            selection.Font.Name = "宋体"
            selection.Font.Size = 16
            selection.Font.Bold = True
            selection.TypeText(title)
            selection.TypeParagraph()

        # Add content if provided
        if content:
            selection = app.Selection
            selection.ParagraphFormat.Alignment = 0  # Left
            selection.Font.Name = "宋体"
            selection.Font.Size = 12
            selection.Font.Bold = False
            for paragraph in content.split("\n\n"):
                selection.TypeText(paragraph)
                selection.TypeParagraph()

        # Save document
        doc.SaveAs(output_path)
        doc.Close()
        app.Quit()

        print(f"Document created: {output_path}")
        return True

    except Exception as e:
        print(f"Error creating document: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Create Word document")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--title", default="", help="Document title")
    parser.add_argument("--content", default="", help="Document content")

    args = parser.parse_args()

    success = create_document(args.output, args.title, args.content)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()