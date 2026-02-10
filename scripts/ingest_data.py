#!/usr/bin/env python3
"""Script to ingest data files into the knowledge base."""

import argparse
import json
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.rag.vector_store import VectorStore
from ingestion.processor import DocumentProcessor
from ingestion.loader import DataLoader

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def main():
    """Main entry point for data ingestion script."""
    parser = argparse.ArgumentParser(
        description="Ingest data files into the knowledge base"
    )
    parser.add_argument(
        "--source",
        type=str,
        required=True,
        help="Path to source file (JSON, CSV, or text)",
    )
    parser.add_argument(
        "--type",
        type=str,
        choices=["json", "csv", "text", "scripts", "intents", "entities", "escalations"],
        default="json",
        help="Type of source data",
    )
    parser.add_argument(
        "--category",
        type=str,
        default="general",
        help="Category for the ingested data",
    )
    parser.add_argument(
        "--text-field",
        type=str,
        default="content",
        help="Field name containing text content",
    )
    args = parser.parse_args()

    source_path = Path(args.source)
    if not source_path.exists():
        logger.error(f"Source file not found: {source_path}")
        sys.exit(1)

    logger.info(f"Ingesting data from: {source_path}")

    # Initialize components
    vector_store = VectorStore()
    loader = DataLoader()
    processor = DocumentProcessor(vector_store=vector_store, loader=loader)

    # Load data based on type
    if args.type == "json":
        data = loader.load_json(source_path)
    elif args.type == "csv":
        data = loader.load_csv(source_path)
    elif args.type == "text":
        text = loader.load_text(source_path)
        data = [{"content": text, "source": source_path.name}]
    elif args.type in ["scripts", "intents", "entities", "escalations"]:
        # Use specialized processing
        data = loader.load_json(source_path)
        category = args.type
        args.category = category
    else:
        logger.error(f"Unsupported type: {args.type}")
        sys.exit(1)

    # Process and ingest
    if args.type == "scripts":
        for item in data:
            doc, meta = processor.process_script(item)
            vector_store.add_documents(
                documents=[doc],
                metadatas=[meta],
                ids=[f"script_{item.get('script_id', 'unknown')}"],
            )
        docs_indexed = len(data)
    elif args.type == "intents":
        for item in data:
            doc, meta = processor.process_intent(item)
            vector_store.add_documents(
                documents=[doc],
                metadatas=[meta],
                ids=[f"intent_{item.get('intent_id', 'unknown')}"],
            )
        docs_indexed = len(data)
    elif args.type == "entities":
        for item in data:
            doc, meta = processor.process_entity(item)
            vector_store.add_documents(
                documents=[doc],
                metadatas=[meta],
                ids=[f"entity_{item.get('name', 'unknown')}"],
            )
        docs_indexed = len(data)
    elif args.type == "escalations":
        for item in data:
            doc, meta = processor.process_escalation(item)
            vector_store.add_documents(
                documents=[doc],
                metadatas=[meta],
                ids=[f"escalation_{item.get('rule_id', 'unknown')}"],
            )
        docs_indexed = len(data)
    else:
        docs_indexed = processor.ingest_raw_data(
            data=data,
            category=args.category,
            text_field=args.text_field,
        )

    logger.info(f"Ingestion complete!")
    logger.info(f"  Documents processed: {len(data)}")
    logger.info(f"  Documents indexed: {docs_indexed}")
    logger.info(f"  Total documents in store: {vector_store.count()}")


if __name__ == "__main__":
    main()
