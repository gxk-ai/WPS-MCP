"""
Tests for skills module.
"""

import pytest
from pathlib import Path
from unittest.mock import MagicMock


class TestSkillLoader:
    """Tests for SkillLoader."""

    def test_loader_init(self):
        """Test SkillLoader initialization."""
        from wps_mcp_server.skills.loader import SkillLoader

        loader = SkillLoader(Path("/tmp/skills"))

        assert loader.skill_dir == Path("/tmp/skills")

    def test_load_default_returns_string(self):
        """Test load returns string content."""
        from wps_mcp_server.skills.loader import SkillLoader

        loader = SkillLoader(Path("/tmp/skills"))
        content, path = loader.load("default")

        assert isinstance(content, str)
        assert isinstance(path, str)

    def test_list_templates(self):
        """Test list_templates method."""
        from wps_mcp_server.skills.loader import SkillLoader

        loader = SkillLoader()
        templates = loader.list_templates()

        assert isinstance(templates, list)


class TestSkillGenerator:
    """Tests for SkillGenerator."""

    def test_generator_init(self):
        """Test SkillGenerator initialization."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator(Path("/tmp/skills"))

        assert gen.used_tools == set()
        assert gen.usage_log == []

    def test_record_tool_usage(self):
        """Test recording tool usage."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator()

        gen.record_tool_usage("open_document")
        gen.record_tool_usage("read_document_content")

        assert "open_document" in gen.used_tools
        assert "read_document_content" in gen.used_tools
        assert len(gen.usage_log) == 2

    def test_generate_skill_returns_path(self):
        """Test generate_skill returns a path."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator(Path("/tmp/skills"))

        path = gen.generate_skill()

        assert isinstance(path, str)
        assert "skill" in path.lower()

    def test_generate_skill_with_specific_tools(self):
        """Test generate_skill with specific tools."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator(Path("/tmp/skills"))

        path = gen.generate_skill(["open_document", "close_document"])

        assert isinstance(path, str)

    def test_clear_usage(self):
        """Test clear_usage method."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator()
        gen.record_tool_usage("open_document")

        gen.clear_usage()

        assert gen.used_tools == set()
        assert gen.usage_log == []

    def test_get_usage_stats(self):
        """Test get_usage_stats method."""
        from wps_mcp_server.skills.generator import SkillGenerator

        gen = SkillGenerator()
        gen.record_tool_usage("open_document")
        gen.record_tool_usage("open_document")

        stats = gen.get_usage_stats()

        assert stats["total_tools"] == 1
        assert stats["total_calls"] == 2
        assert "open_document" in stats["tools"]

    def test_tool_to_template_mapping(self):
        """Test TOOL_TO_TEMPLATE mapping."""
        from wps_mcp_server.skills.generator import SkillGenerator

        mapping = SkillGenerator.TOOL_TO_TEMPLATE

        assert mapping["open_document"] == "document_skill.md"
        assert mapping["insert_table"] == "table_skill.md"
        assert mapping["insert_slide"] == "slide_skill.md"