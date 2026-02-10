"""Tests for data loader."""

import json
import pytest
import tempfile
from pathlib import Path


class TestDataLoader:
    """Test cases for DataLoader."""

    def test_load_json_array(self):
        """Test loading JSON array file."""
        from ingestion.loader import DataLoader

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([{"id": 1}, {"id": 2}], f)
            f.flush()

            loader = DataLoader()
            data = loader.load_json(f.name)

            assert len(data) == 2
            assert data[0]["id"] == 1

    def test_load_json_object(self):
        """Test loading JSON object file."""
        from ingestion.loader import DataLoader

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump({"id": 1, "name": "test"}, f)
            f.flush()

            loader = DataLoader()
            data = loader.load_json(f.name)

            assert len(data) == 1
            assert data[0]["id"] == 1

    def test_load_csv(self):
        """Test loading CSV file."""
        from ingestion.loader import DataLoader

        with tempfile.NamedTemporaryFile(mode="w", suffix=".csv", delete=False) as f:
            f.write("name,value\n")
            f.write("item1,100\n")
            f.write("item2,200\n")
            f.flush()

            loader = DataLoader()
            data = loader.load_csv(f.name)

            assert len(data) == 2
            assert data[0]["name"] == "item1"
            assert data[1]["value"] == "200"

    def test_load_text(self):
        """Test loading text file."""
        from ingestion.loader import DataLoader

        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("Hello, this is test content.")
            f.flush()

            loader = DataLoader()
            data = loader.load_text(f.name)

            assert data == "Hello, this is test content."

    def test_load_json_file_not_found(self):
        """Test loading non-existent file."""
        from ingestion.loader import DataLoader

        loader = DataLoader()

        with pytest.raises(FileNotFoundError):
            loader.load_json("/nonexistent/path/file.json")
