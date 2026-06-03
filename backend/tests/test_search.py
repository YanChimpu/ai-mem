"""Tests for Search — keyword matching with jieba."""
import pytest


class TestSearch:
    """Test suite for Search."""

    def test_search_chinese_keywords(self):
        """Should tokenize and match Chinese text."""
        pytest.skip("Not implemented")

    def test_search_english_keywords(self):
        """Should match English text."""
        pytest.skip("Not implemented")

    def test_search_by_type_filter(self):
        """Should only return results of specified page types."""
        pytest.skip("Not implemented")

    def test_search_empty_query(self):
        """Should return empty list for empty query."""
        pytest.skip("Not implemented")
