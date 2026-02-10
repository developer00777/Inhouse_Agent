#!/usr/bin/env python3
"""Script to index the knowledge base into the vector store."""

import argparse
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
    """Main entry point for indexing script."""
    parser = argparse.ArgumentParser(
        description="Index knowledge base into vector store"
    )
    parser.add_argument(
        "--clear",
        action="store_true",
        help="Clear existing data before indexing",
    )
    parser.add_argument(
        "--kb-path",
        type=str,
        default="./knowledge_base",
        help="Path to knowledge base directory",
    )
    args = parser.parse_args()

    logger.info("Starting knowledge base indexing...")

    # Initialize components
    vector_store = VectorStore()
    loader = DataLoader(knowledge_base_path=args.kb_path)
    processor = DocumentProcessor(vector_store=vector_store, loader=loader)

    # Clear if requested
    if args.clear:
        logger.info("Clearing existing vector store...")
        vector_store.clear()

    # Index knowledge base
    stats = processor.index_knowledge_base()

    logger.info("Indexing complete!")
    logger.info(f"  Entities indexed: {stats['entities']}")
    logger.info(f"  Scripts indexed: {stats['scripts']}")
    logger.info(f"  Intents indexed: {stats['intents']}")
    logger.info(f"  Escalation rules indexed: {stats['escalations']}")
    logger.info(f"  Errors: {stats['errors']}")
    logger.info(f"  Total documents in store: {vector_store.count()}")


if __name__ == "__main__":
    main()
