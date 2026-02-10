"""Admin endpoints for data ingestion and management."""

from fastapi import APIRouter, Request, HTTPException, UploadFile, File
from typing import Any
import json

from src.models.schemas import IngestionRequest, IngestionResponse
from src.rag.vector_store import VectorStore
from ingestion.processor import DocumentProcessor
from ingestion.loader import DataLoader

router = APIRouter()


@router.post("/admin/ingest", response_model=IngestionResponse)
async def ingest_data(request: Request, body: IngestionRequest):
    """Ingest data into the knowledge base."""
    try:
        vector_store = request.app.state.vector_store
        processor = DocumentProcessor(vector_store=vector_store)

        # Parse data based on source type
        if body.source_type == "json":
            if isinstance(body.data, str):
                data = json.loads(body.data)
            else:
                data = body.data

            if not isinstance(data, list):
                data = [data]

        elif body.source_type == "text":
            data = [{"content": body.data}]

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported source type: {body.source_type}",
            )

        # Ingest the data
        docs_indexed = processor.ingest_raw_data(
            data=data,
            category=body.category,
        )

        return IngestionResponse(
            status="success",
            documents_processed=len(data),
            documents_indexed=docs_indexed,
            errors=[],
        )

    except json.JSONDecodeError as e:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid JSON data: {str(e)}",
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}",
        )


@router.post("/admin/ingest/file")
async def ingest_file(
    request: Request,
    file: UploadFile = File(...),
    category: str = "general",
):
    """Ingest a file into the knowledge base."""
    try:
        vector_store = request.app.state.vector_store
        processor = DocumentProcessor(vector_store=vector_store)

        content = await file.read()
        content_str = content.decode("utf-8")

        # Detect file type
        if file.filename.endswith(".json"):
            data = json.loads(content_str)
            if not isinstance(data, list):
                data = [data]
        elif file.filename.endswith(".csv"):
            import csv
            import io
            reader = csv.DictReader(io.StringIO(content_str))
            data = list(reader)
        else:
            data = [{"content": content_str, "source": file.filename}]

        docs_indexed = processor.ingest_raw_data(
            data=data,
            category=category,
        )

        return IngestionResponse(
            status="success",
            documents_processed=len(data),
            documents_indexed=docs_indexed,
            errors=[],
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"File ingestion failed: {str(e)}",
        )


@router.post("/admin/reindex")
async def reindex_knowledge_base(request: Request):
    """Reindex the entire knowledge base."""
    try:
        vector_store = request.app.state.vector_store
        processor = DocumentProcessor(vector_store=vector_store)

        # Clear existing data
        vector_store.clear()

        # Reindex
        stats = processor.index_knowledge_base()

        return {
            "status": "success",
            "stats": stats,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Reindex failed: {str(e)}",
        )


@router.get("/admin/stats")
async def get_stats(request: Request):
    """Get knowledge base statistics."""
    try:
        vector_store = request.app.state.vector_store

        return {
            "total_documents": vector_store.count(),
            "collection_name": vector_store.config.collection_name,
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get stats: {str(e)}",
        )


@router.delete("/admin/clear")
async def clear_knowledge_base(request: Request):
    """Clear all documents from the knowledge base."""
    try:
        vector_store = request.app.state.vector_store
        vector_store.clear()

        return {
            "status": "success",
            "message": "Knowledge base cleared",
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to clear: {str(e)}",
        )
