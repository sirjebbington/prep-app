from __future__ import annotations

from collections import Counter
from typing import Literal, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.db import get_db
from backend.models import StudyResource, SyllabusNode
from backend.routers.exams import get_active_exam
from backend.schemas import (
    ResourceCountsOut,
    ResourceCreateIn,
    ResourceListOut,
    ResourceOut,
    ResourcePatchIn,
    UrlCheckIn,
    UrlCheckOut,
)
from backend.security import require_user
from backend.seed import _prefix_topic
from backend.services.url_checker import check_resource_url, validate_public_http_url
from backend.utils import content_hash

router = APIRouter(tags=["resources"])

_ensured_binds: set[int] = set()


def ensure_resources_table(db: Session) -> None:
    """Lazily create study_resources on existing DBs (e.g., Neon cold starts before cli seed)."""
    bind = db.get_bind()
    bind_key = id(bind)
    if bind_key not in _ensured_binds:
        StudyResource.__table__.create(bind=db.connection(), checkfirst=True)
        _ensured_binds.add(bind_key)


def _clean_optional_url(raw: str | None) -> str | None:
    if raw is None:
        return None
    trimmed = raw.strip()
    if not trimmed:
        return None
    try:
        return validate_public_http_url(trimmed, resolve_dns=False)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


def _build_node_index(
    nodes: list[SyllabusNode],
) -> tuple[dict[str, SyllabusNode], dict[str, list[str]]]:
    by_id: dict[str, SyllabusNode] = {n.id: n for n in nodes}
    children: dict[str, list[str]] = {}
    for n in nodes:
        if n.parent_id:
            children.setdefault(n.parent_id, []).append(n.id)
    return by_id, children


def _subject_for_node(
    node: SyllabusNode | None, nodes_by_id: dict[str, SyllabusNode]
) -> tuple[str | None, str]:
    if node is None:
        return None, ""
    if node.level == "subject":
        return node.id, node.title
    if node.level == "topic" and node.parent_id:
        parent = nodes_by_id.get(node.parent_id)
        if parent is not None:
            return parent.id, parent.title
    return None, ""


def _to_resource_out(
    row: StudyResource,
    nodes_by_id: dict[str, SyllabusNode],
    *,
    is_direct_match: bool = True,
) -> ResourceOut:
    node = nodes_by_id.get(row.node_id)
    subj_id, subj_title = _subject_for_node(node, nodes_by_id)
    return ResourceOut(
        id=row.id,
        exam_id=row.exam_id,
        node_id=row.node_id,
        node_level=node.level if node else "topic",
        node_title=node.title if node else row.node_id,
        node_title_local=node.title_local if node else None,
        subject_id=subj_id,
        subject_title=subj_title,
        paper_code=row.paper_code or (node.paper_code if node else None),
        title=row.title,
        resource_type=row.resource_type,
        url=row.url,
        author_or_source=row.author_or_source,
        description=row.description,
        community_note=row.community_note,
        language=row.language,
        cost=row.cost,
        difficulty=row.difficulty,
        tags=list(row.tags_json or []),
        is_curated=row.is_curated,
        is_verified=row.is_verified,
        verified_meta=dict(row.verified_meta_json) if row.verified_meta_json else None,
        is_bookmarked=row.is_bookmarked,
        is_completed=row.is_completed,
        user_notes=row.user_notes or "",
        user_rating=row.user_rating,
        is_direct_match=is_direct_match,
        order_index=row.order_index,
        created_at=row.created_at,
    )


def _compute_counts(rows: list[StudyResource]) -> ResourceCountsOut:
    by_paper: Counter[str] = Counter()
    by_type: Counter[str] = Counter()
    curated_verified = 0
    user_added = 0
    bookmarked = 0
    completed = 0
    for r in rows:
        if r.paper_code:
            by_paper[r.paper_code] += 1
        by_type[r.resource_type] += 1
        if r.is_curated and r.is_verified:
            curated_verified += 1
        if not r.is_curated:
            user_added += 1
        if r.is_bookmarked:
            bookmarked += 1
        if r.is_completed:
            completed += 1
    return ResourceCountsOut(
        total=len(rows),
        curated_verified=curated_verified,
        user_added=user_added,
        bookmarked=bookmarked,
        completed=completed,
        by_paper=dict(by_paper),
        by_type=dict(by_type),
    )


@router.get("/resources", response_model=ResourceListOut)
def list_resources(
    paper_code: Optional[str] = Query(default=None),
    node_id: Optional[str] = Query(default=None),
    resource_type: Optional[str] = Query(default=None),
    language: Optional[str] = Query(default=None),
    source_filter: Literal[
        "all", "curated", "mine", "bookmarked", "completed", "uncompleted"
    ] = Query(default="all"),
    include_inherited: bool = Query(default=True),
    q: Optional[str] = Query(default=None),
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> ResourceListOut:
    ensure_resources_table(db)
    exam = get_active_exam(db)

    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id, children_map = _build_node_index(nodes)

    all_rows = list(
        db.execute(
            select(StudyResource).where(StudyResource.exam_id == exam.id)
        )
        .scalars()
        .all()
    )
    counts = _compute_counts(all_rows)

    direct_ids: set[str] | None = None
    inherited_ids: set[str] = set()
    if node_id:
        resolved_node_id = _prefix_topic(exam.id, node_id)
        target = nodes_by_id.get(resolved_node_id)
        if target is None:
            return ResourceListOut(items=[], counts=counts)

        if target.level == "paper":
            direct_ids = {target.id}
            for subj_id in children_map.get(target.id, []):
                direct_ids.add(subj_id)
                for topic_id in children_map.get(subj_id, []):
                    direct_ids.add(topic_id)
        elif target.level == "subject":
            direct_ids = {target.id}
            for topic_id in children_map.get(target.id, []):
                direct_ids.add(topic_id)
            if include_inherited and target.parent_id:
                inherited_ids.add(target.parent_id)
        else:
            # topic level: direct matches first, parent subject (+ paper) inherited
            direct_ids = {target.id}
            if include_inherited and target.parent_id:
                inherited_ids.add(target.parent_id)
                parent_node = nodes_by_id.get(target.parent_id)
                if parent_node and parent_node.parent_id:
                    inherited_ids.add(parent_node.parent_id)

    needle = (q or "").strip().lower()
    matched: list[tuple[StudyResource, bool]] = []
    for r in all_rows:
        is_direct = True
        if direct_ids is not None:
            if r.node_id in direct_ids:
                is_direct = True
            elif r.node_id in inherited_ids:
                is_direct = False
            else:
                continue
        elif paper_code and r.paper_code != paper_code:
            continue

        if resource_type and r.resource_type != resource_type:
            continue
        if language and r.language.lower() != language.lower():
            continue

        if source_filter == "curated" and not r.is_curated:
            continue
        if source_filter == "mine" and r.is_curated:
            continue
        if source_filter == "bookmarked" and not r.is_bookmarked:
            continue
        if source_filter == "completed" and not r.is_completed:
            continue
        if source_filter == "uncompleted" and r.is_completed:
            continue

        if needle:
            node = nodes_by_id.get(r.node_id)
            haystack = " ".join(
                [
                    r.title,
                    r.author_or_source,
                    r.description,
                    r.community_note or "",
                    r.user_notes or "",
                    " ".join(r.tags_json or []),
                    node.title if node else "",
                    node.title_local or "" if node else "",
                ]
            ).lower()
            if needle not in haystack:
                continue

        matched.append((r, is_direct))

    # Direct matches first, then bookmarked, then curated order_index, then newest user-added
    matched.sort(
        key=lambda pair: (
            0 if pair[1] else 1,
            0 if pair[0].is_bookmarked else 1,
            0 if pair[0].is_curated else 1,
            pair[0].order_index if pair[0].is_curated else 0,
            -pair[0].created_at.timestamp(),
        )
    )

    items = [
        _to_resource_out(row, nodes_by_id, is_direct_match=is_direct)
        for row, is_direct in matched
    ]
    return ResourceListOut(items=items, counts=counts)


@router.post("/resources", response_model=ResourceOut, status_code=201)
def create_resource(
    payload: ResourceCreateIn,
    _role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> ResourceOut:
    ensure_resources_table(db)
    exam = get_active_exam(db)

    resolved_node_id = _prefix_topic(exam.id, payload.node_id)
    node = db.get(SyllabusNode, resolved_node_id)
    if node is None or node.exam_id != exam.id:
        raise HTTPException(status_code=400, detail="Invalid syllabus paper, subject, or topic.")

    clean_url = _clean_optional_url(payload.url)
    is_verified = False
    verified_meta = None
    if payload.verify_url_now and clean_url:
        try:
            check = check_resource_url(clean_url)
            is_verified = bool(check["reachable"])
            verified_meta = check["verified_meta"]
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    key_part = (clean_url or payload.title).strip().lower()
    ch = content_hash("user", node.id, payload.resource_type, key_part)
    existing = (
        db.execute(
            select(StudyResource).where(
                StudyResource.exam_id == exam.id,
                StudyResource.content_hash == ch,
            )
        )
        .scalars()
        .first()
    )
    if existing is not None:
        raise HTTPException(
            status_code=409,
            detail="A resource with this link or title already exists under this topic.",
        )

    row = StudyResource(
        exam_id=exam.id,
        node_id=node.id,
        paper_code=node.paper_code,
        title=payload.title.strip(),
        resource_type=payload.resource_type,
        url=clean_url,
        author_or_source=payload.author_or_source.strip(),
        description=payload.description.strip(),
        community_note=None,
        language=payload.language,
        cost=payload.cost,
        difficulty=payload.difficulty,
        tags_json=[t.strip() for t in payload.tags if t.strip()],
        is_curated=False,
        is_verified=is_verified,
        verified_meta_json=verified_meta,
        is_bookmarked=payload.is_bookmarked,
        is_completed=False,
        user_notes=payload.user_notes.strip(),
        user_rating=payload.user_rating,
        order_index=500,
        content_hash=ch,
    )
    db.add(row)
    db.commit()
    db.refresh(row)

    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id, _ = _build_node_index(nodes)
    return _to_resource_out(row, nodes_by_id, is_direct_match=True)


@router.patch("/resources/{resource_id}", response_model=ResourceOut)
def update_resource(
    resource_id: int,
    payload: ResourcePatchIn,
    role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> ResourceOut:
    ensure_resources_table(db)
    exam = get_active_exam(db)

    row = db.get(StudyResource, resource_id)
    if row is None or row.exam_id != exam.id:
        raise HTTPException(status_code=404, detail="Resource not found.")

    data = payload.model_dump(exclude_unset=True)
    personal_fields = {"is_bookmarked", "is_completed", "user_notes", "user_rating"}
    core_fields_requested = set(data.keys()) - personal_fields

    if core_fields_requested and row.is_curated and role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Only Admin can edit core details of curated resources. Learners can bookmark, mark studied, rate, and add personal notes.",
        )

    if "is_bookmarked" in data:
        row.is_bookmarked = bool(data["is_bookmarked"])
    if "is_completed" in data:
        row.is_completed = bool(data["is_completed"])
    if "user_notes" in data:
        row.user_notes = (data["user_notes"] or "").strip()
    if "user_rating" in data:
        row.user_rating = data["user_rating"]

    hash_changed = False
    if "node_id" in data and data["node_id"] is not None:
        resolved_node_id = _prefix_topic(exam.id, str(data["node_id"]))
        node = db.get(SyllabusNode, resolved_node_id)
        if node is None or node.exam_id != exam.id:
            raise HTTPException(status_code=400, detail="Invalid syllabus node.")
        row.node_id = node.id
        row.paper_code = node.paper_code
        hash_changed = True

    if "title" in data and data["title"] is not None:
        row.title = str(data["title"]).strip()
        hash_changed = True
    if "resource_type" in data and data["resource_type"] is not None:
        row.resource_type = str(data["resource_type"])
        hash_changed = True
    if "url" in data:
        row.url = _clean_optional_url(data["url"])
        hash_changed = True
    if "author_or_source" in data and data["author_or_source"] is not None:
        row.author_or_source = str(data["author_or_source"]).strip()
    if "description" in data and data["description"] is not None:
        row.description = str(data["description"]).strip()
    if "community_note" in data:
        row.community_note = (
            str(data["community_note"]).strip() if data["community_note"] else None
        )
    if "language" in data and data["language"] is not None:
        row.language = str(data["language"])
    if "cost" in data and data["cost"] is not None:
        row.cost = str(data["cost"])
    if "difficulty" in data and data["difficulty"] is not None:
        row.difficulty = str(data["difficulty"])
    if "tags" in data and data["tags"] is not None:
        row.tags_json = [t.strip() for t in data["tags"] if t.strip()]

    if hash_changed:
        prefix = "curated" if row.is_curated else "user"
        key_part = (row.url or row.title).strip().lower()
        new_hash = content_hash(prefix, row.node_id, row.resource_type, key_part)
        conflict = (
            db.execute(
                select(StudyResource).where(
                    StudyResource.exam_id == exam.id,
                    StudyResource.content_hash == new_hash,
                    StudyResource.id != row.id,
                )
            )
            .scalars()
            .first()
        )
        if conflict is not None:
            raise HTTPException(
                status_code=409,
                detail="Another resource with this link or title already exists under this topic.",
            )
        row.content_hash = new_hash

    db.commit()
    db.refresh(row)

    nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam.id)).scalars().all()
    )
    nodes_by_id, _ = _build_node_index(nodes)
    return _to_resource_out(row, nodes_by_id, is_direct_match=True)


@router.delete("/resources/{resource_id}")
def delete_resource(
    resource_id: int,
    role: str = Depends(require_user),
    db: Session = Depends(get_db),
) -> dict[str, object]:
    ensure_resources_table(db)
    exam = get_active_exam(db)

    row = db.get(StudyResource, resource_id)
    if row is None or row.exam_id != exam.id:
        raise HTTPException(status_code=404, detail="Resource not found.")
    if row.is_curated and role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Curated verified resources can only be removed by an Admin.",
        )

    db.delete(row)
    db.commit()
    return {"deleted": True, "id": resource_id}


@router.post("/resources/check-url", response_model=UrlCheckOut)
def check_url_endpoint(
    payload: UrlCheckIn,
    _role: str = Depends(require_user),
) -> UrlCheckOut:
    try:
        result = check_resource_url(payload.url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return UrlCheckOut(**result)
