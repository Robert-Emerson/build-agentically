from datetime import datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_db, Document, DocumentVersion, Project

router = APIRouter()


class DocumentCreate(BaseModel):
    title: str
    content: str = ""
    document_type: str = "paper"
    metadata: dict | None = None


class DocumentUpdate(BaseModel):
    title: str | None = None
    content: str | None = None
    document_type: str | None = None
    metadata: dict | None = None
    change_summary: str | None = None  # for version tracking


class DocumentResponse(BaseModel):
    id: str
    project_id: str
    title: str
    content: str
    document_type: str
    version: int
    doc_metadata: dict
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentVersionResponse(BaseModel):
    id: str
    document_id: str
    version_number: int
    content: str
    change_summary: str | None
    created_by: str
    created_at: datetime

    model_config = {"from_attributes": True}


async def get_project_or_404(project_id: str, db: AsyncSession) -> Project:
    result = await db.execute(select(Project).where(Project.id == project_id))
    project = result.scalar_one_or_none()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return project


@router.get("", response_model=list[DocumentResponse])
async def list_documents(
    project_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """List all documents in a project."""
    await get_project_or_404(project_id, db)
    result = await db.execute(
        select(Document)
        .where(Document.project_id == project_id)
        .order_by(Document.updated_at.desc())
    )
    return result.scalars().all()


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def create_document(
    project_id: str,
    document: DocumentCreate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Create a new document in a project."""
    await get_project_or_404(project_id, db)

    db_document = Document(
        project_id=project_id,
        title=document.title,
        content=document.content,
        document_type=document.document_type,
        doc_metadata=document.metadata or {},
    )
    db.add(db_document)
    await db.flush()
    await db.refresh(db_document)
    return db_document


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    project_id: str,
    document_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Get a document by ID."""
    await get_project_or_404(project_id, db)
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.project_id == project_id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    return document


@router.patch("/{document_id}", response_model=DocumentResponse)
async def update_document(
    project_id: str,
    document_id: str,
    document_update: DocumentUpdate,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Update a document. Creates a version if content changes."""
    await get_project_or_404(project_id, db)
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.project_id == project_id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    update_data = document_update.model_dump(exclude_unset=True)
    change_summary = update_data.pop("change_summary", None)

    # Map metadata to doc_metadata (SQLAlchemy reserves 'metadata')
    if "metadata" in update_data:
        update_data["doc_metadata"] = update_data.pop("metadata")

    # If content is changing, create a version record
    if "content" in update_data and update_data["content"] != document.content:
        version = DocumentVersion(
            document_id=document.id,
            version_number=document.version,
            content=document.content,
            change_summary=change_summary,
            created_by="user",
        )
        db.add(version)
        document.version += 1

    for field, value in update_data.items():
        setattr(document, field, value)

    await db.flush()
    await db.refresh(document)
    return document


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    project_id: str,
    document_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Delete a document."""
    await get_project_or_404(project_id, db)
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.project_id == project_id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    await db.delete(document)


@router.get("/{document_id}/versions", response_model=list[DocumentVersionResponse])
async def list_document_versions(
    project_id: str,
    document_id: str,
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """List all versions of a document."""
    await get_project_or_404(project_id, db)
    result = await db.execute(
        select(Document).where(
            Document.id == document_id,
            Document.project_id == project_id,
        )
    )
    document = result.scalar_one_or_none()
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    versions_result = await db.execute(
        select(DocumentVersion)
        .where(DocumentVersion.document_id == document_id)
        .order_by(DocumentVersion.version_number.desc())
    )
    return versions_result.scalars().all()
