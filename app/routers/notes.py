from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.models import Note, SharedNote, User
from app.schemas import (
    NoteSchema,
    NoteResponse,
    ShareSchema
)
from app.dependencies import (
    get_db,
    get_current_user
)

router = APIRouter()


@router.post("/notes", response_model=NoteResponse, status_code=201)
def create_note(
    data: NoteSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = Note(
        title=data.title,
        content=data.content,
        owner_id=current_user.id
    )

    db.add(note)
    db.commit()
    db.refresh(note)

    return note


@router.get("/notes", response_model=list[NoteResponse])
def get_notes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return db.query(Note).filter(
        Note.owner_id == current_user.id
    ).all()


@router.get("/notes/{note_id}", response_model=NoteResponse)
def get_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = db.query(Note).filter(
        Note.id == note_id
    ).first()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    shared = db.query(SharedNote).filter(
        SharedNote.note_id == note_id,
        SharedNote.user_id == current_user.id
    ).first()

    if note.owner_id != current_user.id and not shared:
        raise HTTPException(
            status_code=403,
            detail="Access denied"
        )

    return note


@router.put("/notes/{note_id}", response_model=NoteResponse)
def update_note(
    note_id: int,
    data: NoteSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = db.query(Note).filter(
        Note.id == note_id,
        Note.owner_id == current_user.id
    ).first()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note.title = data.title
    note.content = data.content
    note.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(note)

    return note


@router.delete("/notes/{note_id}", status_code=204)
def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = db.query(Note).filter(
        Note.id == note_id,
        Note.owner_id == current_user.id
    ).first()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    db.delete(note)
    db.commit()

    return


@router.post("/notes/{note_id}/share")
def share_note(
    note_id: int,
    data: ShareSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = db.query(Note).filter(
        Note.id == note_id,
        Note.owner_id == current_user.id
    ).first()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    user = db.query(User).filter(
        User.email == data.share_with_email
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    shared = SharedNote(
        note_id=note_id,
        user_id=user.id
    )

    db.add(shared)
    db.commit()

    return {
        "message": "Note shared successfully"
    }


@router.patch("/notes/{note_id}/pin")
def pin_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    note = db.query(Note).filter(
        Note.id == note_id,
        Note.owner_id == current_user.id
    ).first()

    if not note:
        raise HTTPException(
            status_code=404,
            detail="Note not found"
        )

    note.is_pinned = not note.is_pinned

    db.commit()

    return {
        "message": "Pin updated",
        "is_pinned": note.is_pinned
    }