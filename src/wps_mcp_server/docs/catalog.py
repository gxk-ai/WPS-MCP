"""
WPS API documentation module.

Provides indexing and search for WPS API documentation.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class DocCatalog:
    """Catalog of WPS API documentation."""

    def __init__(self, doc_dir: Optional[Path] = None):
        """Initialize documentation catalog."""
        self.doc_dir = doc_dir or Path(__file__).parent / "indexed_docs"
        self.index: Dict[str, Dict] = {}
        self._load_index()

    def _load_index(self) -> None:
        """Load documentation index."""
        index_file = self.doc_dir / "index.json"

        if index_file.exists():
            try:
                with open(index_file, "r", encoding="utf-8") as f:
                    self.index = json.load(f)
                logger.info(f"Loaded documentation index: {len(self.index)} entries")
            except Exception as e:
                logger.warning(f"Failed to load index: {e}")
                self.index = {}
        else:
            logger.info("No documentation index found, will be empty")

    def search(self, query: str, limit: int = 10) -> List[Dict]:
        """Search documentation by query."""
        results = []

        query_lower = query.lower()

        for key, entry in self.index.items():
            # Search in title, description, keywords
            title = entry.get("title", "").lower()
            description = entry.get("description", "").lower()
            keywords = entry.get("keywords", [])

            score = 0

            if query_lower in title:
                score += 10
            if query_lower in description:
                score += 5
            for kw in keywords:
                if query_lower in kw.lower():
                    score += 3

            if score > 0:
                results.append({
                    "key": key,
                    "title": entry.get("title"),
                    "description": entry.get("description"),
                    "path": entry.get("path"),
                    "score": score,
                })

        # Sort by score and limit
        results.sort(key=lambda x: x["score"], reverse=True)
        return results[:limit]

    def get_doc(self, key: str) -> Optional[str]:
        """Get documentation content by key."""
        entry = self.index.get(key)
        if not entry:
            return None

        doc_path = self.doc_dir / entry.get("path", "")
        if doc_path.exists():
            try:
                return doc_path.read_text(encoding="utf-8")
            except Exception:
                return None

        return None

    def list_all(self) -> List[str]:
        """List all documentation keys."""
        return list(self.index.keys())

    def get_categories(self) -> Dict[str, List[str]]:
        """Get documentation organized by category."""
        categories: Dict[str, List[str]] = {}

        for key, entry in self.index.items():
            category = entry.get("category", "uncategorized")
            if category not in categories:
                categories[category] = []
            categories[category].append(key)

        return categories


class DocSearch:
    """Search utility for WPS documentation."""

    def __init__(self, catalog: Optional[DocCatalog] = None):
        """Initialize search."""
        self.catalog = catalog or DocCatalog()

    def find_api(self, api_name: str) -> Optional[Dict]:
        """Find documentation for a specific API."""
        results = self.catalog.search(api_name, limit=1)
        return results[0] if results else None

    def find_by_component(self, component: str) -> List[Dict]:
        """Find all documentation for a component."""
        results = self.catalog.search(component, limit=50)
        return [r for r in results if component.lower() in r.get("title", "").lower()]

    def find_examples(self, topic: str) -> List[Dict]:
        """Find example documentation for a topic."""
        results = self.catalog.search(f"example {topic}", limit=10)
        return results