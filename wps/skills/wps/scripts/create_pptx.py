"""
Create a simple PowerPoint presentation with specified slides.

Usage:
    python create_pptx.py --output path/to/output.pptx --title "Presentation Title"
"""

import argparse
import sys
from pathlib import Path

try:
    import win32com.client
except ImportError:
    print("Error: pywin32 not installed. Run: pip install pywin32")
    sys.exit(1)


# Layout codes
LAYOUTS = {
    "title": 1,
    "content": 2,
    "blank": 12,
}


def create_presentation(
    output_path: str,
    title: str = "",
    slides: list = None
) -> bool:
    """Create a PowerPoint presentation."""
    try:
        app = win32com.client.Dispatch("KWpp.Application")
        app.Visible = False

        pres = app.Presentations.Add()

        # Add title slide
        slide_count = pres.Slides.Count
        slide = pres.Slides.Add(slide_count + 1, LAYOUTS["title"])

        if title:
            # Set title
            for shape in slide.Shapes:
                if shape.HasTextFrame:
                    shape.TextFrame.TextRange.Text = title
                    break

        # Add additional slides
        if slides:
            for slide_info in slides:
                layout = slide_info.get("layout", "content")
                layout_code = LAYOUTS.get(layout, 2)

                slide_count = pres.Slides.Count
                slide = pres.Slides.Add(slide_count + 1, layout_code)

                if "title" in slide_info:
                    for shape in slide.Shapes:
                        if shape.HasTextFrame:
                            shape.TextFrame.TextRange.Text = slide_info["title"]
                            break

                if "content" in slide_info:
                    # Find content placeholder
                    for i, shape in enumerate(slide.Shapes):
                        if i > 0 and shape.HasTextFrame:
                            shape.TextFrame.TextRange.Text = slide_info["content"]
                            break

        # Save presentation
        pres.SaveAs(output_path)
        pres.Close()
        app.Quit()

        print(f"Presentation created: {output_path}")
        return True

    except Exception as e:
        print(f"Error creating presentation: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="Create PowerPoint presentation")
    parser.add_argument("--output", required=True, help="Output file path")
    parser.add_argument("--title", default="", help="Presentation title")
    parser.add_argument("--slide", action="append", help="Slide in format 'layout:title:content'")

    args = parser.parse_args()

    slides = []
    if args.slide:
        for s in args.slide:
            parts = s.split(":")
            slide_info = {"layout": parts[0] if len(parts) > 0 else "content"}
            if len(parts) > 1:
                slide_info["title"] = parts[1]
            if len(parts) > 2:
                slide_info["content"] = parts[2]
            slides.append(slide_info)

    success = create_presentation(args.output, args.title, slides)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()