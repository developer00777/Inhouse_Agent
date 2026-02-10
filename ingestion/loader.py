"""Data loader for knowledge base files."""

import csv
import json
import logging
from pathlib import Path
from typing import Any, Generator

logger = logging.getLogger(__name__)


class DataLoader:
    """Load data from various file formats."""

    def __init__(self, knowledge_base_path: str = "./knowledge_base"):
        """Initialize data loader."""
        self.kb_path = Path(knowledge_base_path)

    def load_json(self, file_path: Path | str) -> list[dict[str, Any]]:
        """Load data from a JSON file."""
        file_path = Path(file_path)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                # Handle both single objects and arrays
                if isinstance(data, list):
                    return data
                return [data]
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON file {file_path}: {e}")
            raise
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise

    def load_csv(self, file_path: Path | str) -> list[dict[str, Any]]:
        """Load data from a CSV file."""
        file_path = Path(file_path)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                return list(reader)
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise

    def load_text(self, file_path: Path | str) -> str:
        """Load data from a text file."""
        file_path = Path(file_path)
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            logger.error(f"File not found: {file_path}")
            raise

    def load_all_json(self, directory: Path | str | None = None) -> Generator[tuple[Path, list[dict]], None, None]:
        """Load all JSON files from a directory."""
        directory = Path(directory) if directory else self.kb_path
        for json_file in directory.rglob("*.json"):
            try:
                data = self.load_json(json_file)
                yield json_file, data
            except Exception as e:
                logger.error(f"Error loading {json_file}: {e}")
                continue

    def load_entities(self) -> list[dict[str, Any]]:
        """Load all entities from the knowledge base."""
        entities = []
        entities_path = self.kb_path / "entities"
        if entities_path.exists():
            for _, data in self.load_all_json(entities_path):
                entities.extend(data)
        return entities

    def load_scripts(self) -> list[dict[str, Any]]:
        """Load all scripts from the knowledge base."""
        scripts = []
        scripts_path = self.kb_path / "scripts"
        if scripts_path.exists():
            for _, data in self.load_all_json(scripts_path):
                scripts.extend(data)
        return scripts

    def load_intents(self) -> list[dict[str, Any]]:
        """Load all intents from the knowledge base."""
        intents = []
        intents_path = self.kb_path / "intents"
        if intents_path.exists():
            for _, data in self.load_all_json(intents_path):
                intents.extend(data)
        return intents

    def load_escalations(self) -> list[dict[str, Any]]:
        """Load all escalation rules from the knowledge base."""
        rules = []
        escalations_path = self.kb_path / "escalations"
        if escalations_path.exists():
            for _, data in self.load_all_json(escalations_path):
                rules.extend(data)
        return rules
