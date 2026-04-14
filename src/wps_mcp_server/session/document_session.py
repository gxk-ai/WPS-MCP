"""
Document session management.

Manages state and operations for a single document.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional, Dict
import logging

logger = logging.getLogger(__name__)


@dataclass
class DocumentSession:
    """Session for a single WPS document."""

    session_id: str
    document: Any  # COM document object
    component: str
    file_path: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    modified: bool = False

    def read_content(self, range_spec: Optional[Dict] = None) -> str:
        """Read document content."""
        try:
            if self.component == "wps":
                if range_spec:
                    start = range_spec.get("start", 0)
                    end = range_spec.get("end", -1)
                    content = self.document.Range(start, end).Text
                else:
                    content = self.document.Content.Text
                return content.strip()

            elif self.component == "et":
                # For Excel, read from active sheet or specified range
                sheet = range_spec.get("sheet", self.document.ActiveSheet)
                cells = range_spec.get("cells", "A1:Z100")

                if isinstance(sheet, str):
                    sheet = self.document.Worksheets(sheet)

                range_obj = sheet.Range(cells)
                # Get values as 2D array
                values = range_obj.Value
                if values:
                    # Convert to string representation
                    if isinstance(values, (list, tuple)):
                        return "\n".join(
                            "\t".join(str(cell) if cell else "" for cell in row)
                            for row in values
                        )
                    return str(values)
                return ""

            elif self.component == "wpp":
                # For presentations, read slide content
                slide_index = range_spec.get("slide_index", 1) if range_spec else 1
                slide = self.document.Slides(slide_index)

                content_parts = []
                for shape in slide.Shapes:
                    if shape.HasTextFrame:
                        if shape.TextFrame.HasText:
                            content_parts.append(shape.TextFrame.TextRange.Text)

                return "\n".join(content_parts)

        except Exception as e:
            logger.error(f"Error reading content: {e}")
            return f"Error reading content: {str(e)}"

    def write_content(self, content: str, position: Optional[Dict] = None) -> None:
        """Write content to document."""
        try:
            if self.component == "wps":
                if position:
                    start = position.get("start", 0)
                    end = position.get("end", start)
                    range_obj = self.document.Range(start, end)
                    range_obj.Text = content
                else:
                    self.document.Content.InsertAfter(content)

            elif self.component == "et":
                sheet = position.get("sheet", self.document.ActiveSheet) if position else self.document.ActiveSheet
                cells = position.get("cells", "A1") if position else "A1"

                if isinstance(sheet, str):
                    sheet = self.document.Worksheets(sheet)

                # Parse content - can be single value or 2D array string
                if "\n" in content and "\t" in content:
                    # 2D array
                    rows = [row.split("\t") for row in content.split("\n")]
                    sheet.Range(cells).Value = rows
                else:
                    sheet.Range(cells).Value = content

            elif self.component == "wpp":
                slide_index = position.get("slide_index", 1) if position else 1
                shape_index = position.get("shape_index", 1) if position else 1

                slide = self.document.Slides(slide_index)
                shape = slide.Shapes(shape_index)

                if shape.HasTextFrame:
                    shape.TextFrame.TextRange.Text = content

            self.modified = True
            logger.info(f"Content written to {self.session_id}")

        except Exception as e:
            logger.error(f"Error writing content: {e}")
            raise

    def save(self, path: Optional[str] = None, format: Optional[str] = None) -> None:
        """Save document."""
        try:
            if path:
                if format:
                    format_map = self._get_format_map()
                    format_code = format_map.get(format, self._default_format())
                    self.document.SaveAs(path, FileFormat=format_code)
                else:
                    self.document.SaveAs(path)
                self.file_path = path
                logger.info(f"Document saved to {path}")
            else:
                if self.file_path:
                    self.document.Save()
                    logger.info("Document saved")
                else:
                    raise ValueError("No file path specified for new document")

            self.modified = False

        except Exception as e:
            logger.error(f"Error saving document: {e}")
            raise

    def close(self, save: bool = False) -> None:
        """Close document."""
        try:
            self.document.Close(SaveChanges=save)
            logger.info(f"Session {self.session_id} closed")
        except Exception as e:
            logger.warning(f"Error closing document: {e}")

    def execute_macro(self, code: str) -> str:
        """Execute VBA macro."""
        try:
            # Access parent application
            if self.component == "wps":
                app = self.document.Application
            elif self.component == "et":
                app = self.document.Application
            elif self.component == "wpp":
                app = self.document.Application

            result = app.Run(code)
            self.modified = True
            logger.info(f"Macro executed: {code}")
            return str(result) if result else "Macro executed successfully"

        except Exception as e:
            logger.error(f"Macro execution failed: {e}")
            return f"Error: {str(e)}"

    def get_info(self) -> Dict:
        """Get session information."""
        return {
            "session_id": self.session_id,
            "component": self.component,
            "file_path": self.file_path,
            "modified": self.modified,
            "created_at": self.created_at.isoformat(),
        }

    def _get_format_map(self) -> Dict[str, int]:
        """Get file format codes."""
        if self.component == "wps":
            return {"docx": 16, "doc": 0, "pdf": 17, "txt": 7, "html": 8, "rtf": 6}
        elif self.component == "et":
            return {"xlsx": 51, "xls": 43, "csv": 6, "pdf": 57}
        elif self.component == "wpp":
            return {"pptx": 24, "ppt": 1, "pdf": 32}
        return {}

    def _default_format(self) -> int:
        """Get default format code."""
        defaults = {"wps": 16, "et": 51, "wpp": 24}
        return defaults.get(self.component, 16)