from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import GlossaryEntry

router = APIRouter(prefix="/api/v1/glossary", tags=["glossary"])

ALL_LETTERS = ["0-9"] + [chr(c) for c in range(ord("a"), ord("z") + 1)]


@router.get("")
def list_glossary(
    q: str = Query(default="", max_length=120),
    db: Session = Depends(get_db),
):
    entries = db.query(GlossaryEntry).order_by(GlossaryEntry.term.asc()).all()
    needle = q.strip().lower()
    if needle:
        entries = [
            e for e in entries
            if needle in e.term.lower() or needle in e.definition.lower()
        ]

    counts = {lt: 0 for lt in ALL_LETTERS}
    grouped: dict[str, list[dict]] = {lt: [] for lt in ALL_LETTERS}
    for e in entries:
        counts[e.letter_group] = counts.get(e.letter_group, 0) + 1
        grouped.setdefault(e.letter_group, []).append(
            {
                "slug": e.slug,
                "term": e.term,
                "letter_group": e.letter_group,
                "definition": e.definition,
                "related_lesson_slug": e.related_lesson_slug,
            }
        )

    return {
        "total_terms": len(entries),
        "letters": [{"letter": lt, "count": counts[lt]} for lt in ALL_LETTERS],
        "groups": {lt: items for lt, items in grouped.items() if items},
    }


@router.get("/{letter}")
def get_glossary_letter(letter: str, db: Session = Depends(get_db)):
    normalized = letter.lower()
    if normalized not in ALL_LETTERS:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Glossary letter group not found")

    all_entries = db.query(GlossaryEntry).all()
    counts = {lt: 0 for lt in ALL_LETTERS}
    filtered = []
    for e in all_entries:
        counts[e.letter_group] = counts.get(e.letter_group, 0) + 1
        if e.letter_group == normalized:
            filtered.append(
                {
                    "slug": e.slug,
                    "term": e.term,
                    "letter_group": e.letter_group,
                    "definition": e.definition,
                    "related_lesson_slug": e.related_lesson_slug,
                }
            )
    filtered.sort(key=lambda x: x["term"].lower())

    return {
        "letter": normalized,
        "letters": [{"letter": lt, "count": counts[lt]} for lt in ALL_LETTERS],
        "terms": filtered,
    }
