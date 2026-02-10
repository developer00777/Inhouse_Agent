"""Document processor for knowledge base ingestion."""

import json
import logging
from typing import Any

from src.rag.vector_store import VectorStore
from ingestion.loader import DataLoader
from ingestion.chunker import TextChunker

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process and index documents into the vector store."""

    def __init__(
        self,
        vector_store: VectorStore,
        loader: DataLoader | None = None,
        chunker: TextChunker | None = None,
    ):
        """Initialize processor."""
        self.vector_store = vector_store
        self.loader = loader or DataLoader()
        self.chunker = chunker or TextChunker()

    def process_entity(self, entity: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Process an entity into document and metadata."""
        # Build document text from entity
        name = entity.get("name", "Unknown")
        entity_type = entity.get("entity_type", "general")
        attributes = entity.get("attributes", {})

        # Create searchable text
        attr_text = " ".join(f"{k}: {v}" for k, v in attributes.items())
        document = f"Entity: {name}\nType: {entity_type}\n{attr_text}"

        metadata = {
            "category": "entities",
            "entity_type": entity_type,
            "name": name,
            "source": f"entity_{name}",
        }

        return document, metadata

    def process_script(self, script: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Process a script into document and metadata."""
        script_id = script.get("script_id", "unknown")
        intent = script.get("intent", "general")
        triggers = script.get("triggers", [])
        response = script.get("response_template", "")
        keywords = script.get("keywords", [])

        # Create searchable text
        document = (
            f"Script: {script_id}\n"
            f"Intent: {intent}\n"
            f"Triggers: {', '.join(triggers)}\n"
            f"Keywords: {', '.join(keywords)}\n"
            f"Response: {response}"
        )

        metadata = {
            "category": "scripts",
            "script_id": script_id,
            "intent": intent,
            "keywords": json.dumps(keywords),
            "source": f"script_{script_id}",
        }

        return document, metadata

    def process_intent(self, intent: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Process an intent into document and metadata."""
        intent_id = intent.get("intent_id", "unknown")
        name = intent.get("name", intent_id)
        keywords = intent.get("keywords", [])
        responses = intent.get("suggested_responses", [])

        # Create searchable text
        document = (
            f"Intent: {name}\n"
            f"Keywords: {', '.join(keywords)}\n"
            f"Suggested responses: {' | '.join(responses)}"
        )

        metadata = {
            "category": "intents",
            "intent_id": intent_id,
            "name": name,
            "keywords": json.dumps(keywords),
            "source": f"intent_{intent_id}",
        }

        return document, metadata

    def process_escalation(self, rule: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        """Process an escalation rule into document and metadata."""
        rule_id = rule.get("rule_id", "unknown")
        triggers = rule.get("triggers", [])
        priority = rule.get("priority", "medium")
        routing = rule.get("routing", "default")

        # Create searchable text
        document = (
            f"Escalation Rule: {rule_id}\n"
            f"Triggers: {', '.join(triggers)}\n"
            f"Priority: {priority}\n"
            f"Routing: {routing}"
        )

        metadata = {
            "category": "escalations",
            "rule_id": rule_id,
            "priority": priority,
            "routing": routing,
            "source": f"escalation_{rule_id}",
        }

        return document, metadata

    def index_knowledge_base(self) -> dict[str, int]:
        """Index the entire knowledge base."""
        stats = {
            "entities": 0,
            "scripts": 0,
            "intents": 0,
            "escalations": 0,
            "errors": 0,
        }

        documents = []
        metadatas = []
        ids = []

        # Process entities
        try:
            entities = self.loader.load_entities()
            for entity in entities:
                doc, meta = self.process_entity(entity)
                documents.append(doc)
                metadatas.append(meta)
                ids.append(f"entity_{entity.get('name', stats['entities'])}")
                stats["entities"] += 1
        except Exception as e:
            logger.error(f"Error processing entities: {e}")
            stats["errors"] += 1

        # Process scripts
        try:
            scripts = self.loader.load_scripts()
            for script in scripts:
                doc, meta = self.process_script(script)
                documents.append(doc)
                metadatas.append(meta)
                ids.append(f"script_{script.get('script_id', stats['scripts'])}")
                stats["scripts"] += 1
        except Exception as e:
            logger.error(f"Error processing scripts: {e}")
            stats["errors"] += 1

        # Process intents
        try:
            intents = self.loader.load_intents()
            for intent in intents:
                doc, meta = self.process_intent(intent)
                documents.append(doc)
                metadatas.append(meta)
                ids.append(f"intent_{intent.get('intent_id', stats['intents'])}")
                stats["intents"] += 1
        except Exception as e:
            logger.error(f"Error processing intents: {e}")
            stats["errors"] += 1

        # Process escalations
        try:
            escalations = self.loader.load_escalations()
            for rule in escalations:
                doc, meta = self.process_escalation(rule)
                documents.append(doc)
                metadatas.append(meta)
                ids.append(f"escalation_{rule.get('rule_id', stats['escalations'])}")
                stats["escalations"] += 1
        except Exception as e:
            logger.error(f"Error processing escalations: {e}")
            stats["errors"] += 1

        # Index all documents
        if documents:
            self.vector_store.add_documents(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
            )

        logger.info(f"Indexed knowledge base: {stats}")
        return stats

    def ingest_raw_data(
        self,
        data: list[dict[str, Any]],
        category: str = "general",
        text_field: str = "content",
    ) -> int:
        """Ingest raw data into the vector store."""
        documents = []
        metadatas = []
        ids = []

        for i, item in enumerate(data):
            text = item.get(text_field, str(item))

            # Chunk if needed
            chunks = self.chunker.chunk_text(text)

            for j, chunk in enumerate(chunks):
                documents.append(chunk)
                metadatas.append({
                    "category": category,
                    "source": item.get("source", f"raw_{i}"),
                    "chunk_index": j,
                })
                ids.append(f"{category}_{i}_{j}")

        if documents:
            self.vector_store.add_documents(
                documents=documents,
                metadatas=metadatas,
                ids=ids,
            )

        return len(documents)
