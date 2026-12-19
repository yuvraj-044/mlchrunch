from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import LessonNote, UploadedFile, User, Workspace
from ..schemas import NoteCreateRequest, NoteUpdateRequest, WorkspaceCreateRequest
from ..security import get_current_user
from ..services.profiler_service import profile_uploaded_bytes
from ..services.storage_service import StorageService

router = APIRouter(prefix="/api/v1", tags=["workspaces"])

MAX_UPLOAD_BYTES = 5 * 1024 * 1024
ALLOWED_EXTENSIONS = {".csv", ".json", ".md", ".txt"}


@router.get("/workspaces")
def list_workspaces(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(Workspace)
        .filter(Workspace.user_id == user.id)
        .order_by(Workspace.created_at.desc())
        .all()
    )
    files = db.query(UploadedFile).filter(UploadedFile.user_id == user.id).all()
    notes = db.query(LessonNote).filter(LessonNote.user_id == user.id).all()

    return {
        "workspaces": [
            {
                "id": w.id,
                "name": w.name,
                "description": w.description,
                "created_at": w.created_at,
                "file_count": sum(1 for f in files if f.workspace_id == w.id),
                "note_count": sum(1 for n in notes if n.workspace_id == w.id),
            }
            for w in items
        ]
    }


@router.post("/workspaces", status_code=status.HTTP_201_CREATED)
def create_workspace(
    payload: WorkspaceCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ws = Workspace(
        user_id=user.id,
        name=payload.name.strip(),
        description=payload.description.strip(),
    )
    db.add(ws)
    db.commit()
    db.refresh(ws)
    return {"id": ws.id, "name": ws.name, "description": ws.description, "created_at": ws.created_at}


@router.delete("/workspaces/{workspace_id}")
def delete_workspace(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ws = db.get(Workspace, workspace_id)
    if not ws or ws.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    storage = StorageService()
    for f in db.query(UploadedFile).filter(UploadedFile.workspace_id == ws.id, UploadedFile.user_id == user.id).all():
        storage.delete_file(f.storage_path)
    db.delete(ws)
    db.commit()
    return {"deleted": True}


@router.get("/workspaces/{workspace_id}/files")
def list_workspace_files(
    workspace_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ws = db.get(Workspace, workspace_id)
    if not ws or ws.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    files = (
        db.query(UploadedFile)
        .filter(UploadedFile.workspace_id == workspace_id, UploadedFile.user_id == user.id)
        .order_by(UploadedFile.created_at.desc())
        .all()
    )
    return {
        "files": [
            {
                "id": f.id,
                "workspace_id": f.workspace_id,
                "filename": f.filename,
                "content_type": f.content_type,
                "size_bytes": f.size_bytes,
                "profile_summary": f.profile_summary,
                "created_at": f.created_at,
            }
            for f in files
        ]
    }


@router.post("/workspaces/{workspace_id}/files", status_code=status.HTTP_201_CREATED)
async def upload_workspace_file(
    workspace_id: str,
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ws = db.get(Workspace, workspace_id)
    if not ws or ws.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")

    filename = file.filename or "upload.txt"
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {', '.join(sorted(ALLOWED_EXTENSIONS))}",
        )

    content = await file.read()
    if len(content) == 0:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE, detail="File exceeds 5 MB limit")

    storage = StorageService()
    rel_path = storage.save_file(user.id, workspace_id, filename, content, file.content_type or "text/plain")
    profile = profile_uploaded_bytes(filename, content)

    record = UploadedFile(
        workspace_id=workspace_id,
        user_id=user.id,
        filename=filename,
        content_type=file.content_type or "text/plain",
        size_bytes=len(content),
        storage_path=rel_path,
        profile_summary=profile,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "workspace_id": record.workspace_id,
        "filename": record.filename,
        "size_bytes": record.size_bytes,
        "profile_summary": record.profile_summary,
        "created_at": record.created_at,
    }


@router.get("/files/{file_id}/download")
def download_file(
    file_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.get(UploadedFile, file_id)
    if not record or record.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    storage = StorageService()
    data = storage.read_file(record.storage_path)
    return Response(
        content=data,
        media_type=record.content_type or "application/octet-stream",
        headers={"Content-Disposition": f'attachment; filename="{record.filename}"'},
    )


@router.delete("/files/{file_id}")
def delete_file(
    file_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    record = db.get(UploadedFile, file_id)
    if not record or record.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="File not found")
    StorageService().delete_file(record.storage_path)
    db.delete(record)
    db.commit()
    return {"deleted": True}


@router.get("/notes")
def list_notes(
    lesson_slug: str | None = None,
    workspace_id: str | None = None,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    q = db.query(LessonNote).filter(LessonNote.user_id == user.id)
    if lesson_slug:
        q = q.filter(LessonNote.lesson_slug == lesson_slug)
    if workspace_id:
        q = q.filter(LessonNote.workspace_id == workspace_id)
    notes = q.order_by(LessonNote.updated_at.desc()).all()
    return {
        "notes": [
            {
                "id": n.id,
                "lesson_slug": n.lesson_slug,
                "workspace_id": n.workspace_id,
                "content": n.content,
                "created_at": n.created_at,
                "updated_at": n.updated_at,
            }
            for n in notes
        ]
    }


@router.post("/notes", status_code=status.HTTP_201_CREATED)
def create_note(
    payload: NoteCreateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.workspace_id:
        ws = db.get(Workspace, payload.workspace_id)
        if not ws or ws.user_id != user.id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Workspace not found")
    note = LessonNote(
        user_id=user.id,
        workspace_id=payload.workspace_id,
        lesson_slug=payload.lesson_slug.strip(),
        content=payload.content.strip(),
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return {
        "id": note.id,
        "lesson_slug": note.lesson_slug,
        "workspace_id": note.workspace_id,
        "content": note.content,
        "created_at": note.created_at,
        "updated_at": note.updated_at,
    }


@router.patch("/notes/{note_id}")
def update_note(
    note_id: str,
    payload: NoteUpdateRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.get(LessonNote, note_id)
    if not note or note.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    note.content = payload.content.strip()
    db.commit()
    db.refresh(note)
    return {"id": note.id, "content": note.content, "updated_at": note.updated_at}


@router.delete("/notes/{note_id}")
def delete_note(
    note_id: str,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    note = db.get(LessonNote, note_id)
    if not note or note.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    db.delete(note)
    db.commit()
    return {"deleted": True}
