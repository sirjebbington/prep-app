from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import Card, Exam, Pyq, SourceProfile, StudyResource, SyllabusNode
from backend.utils import content_hash


def _prefix_topic(exam_id: str, raw_id: str) -> str:
    prefix = f"{exam_id}:"
    return raw_id if raw_id.startswith(prefix) else f"{prefix}{raw_id}"


def _load_seed_dict(data_or_path: dict[str, Any] | str | Path) -> dict[str, Any]:
    if isinstance(data_or_path, dict):
        return data_or_path

    path = Path(data_or_path)
    base_dir = path.parent
    with path.open("r", encoding="utf-8") as fh:
        data = json.load(fh)

    includes = data.get("includes") or {}
    if isinstance(includes, dict):
        if "cards" in includes and "cards" not in data:
            cards_path = base_dir / includes["cards"]
            with cards_path.open("r", encoding="utf-8") as fh:
                data["cards"] = json.load(fh)
        if "pyqs" in includes and "pyqs" not in data:
            pyqs_path = base_dir / includes["pyqs"]
            with pyqs_path.open("r", encoding="utf-8") as fh:
                data["pyqs"] = json.load(fh)
        if "resources" in includes and "resources" not in data:
            res_path = base_dir / includes["resources"]
            if res_path.exists():
                with res_path.open("r", encoding="utf-8") as fh:
                    data["resources"] = json.load(fh)
        if "prep_guide_markdown_file" in includes:
            guide_path = base_dir / includes["prep_guide_markdown_file"]
            with guide_path.open("r", encoding="utf-8") as fh:
                data.setdefault("exam", {})["prep_guide_markdown"] = fh.read()
    return data


def _upsert_syllabus_nodes(
    db: Session,
    exam_id: str,
    nodes: list[dict[str, Any]],
    parent_id: str | None = None,
    inherited_paper_code: str | None = None,
    inherited_skill_test: bool = False,
) -> int:
    count = 0
    for idx, node in enumerate(nodes):
        raw_id = str(node["id"])
        full_id = _prefix_topic(exam_id, raw_id)
        level = str(node["level"])
        paper_code = node.get("paper_code") or inherited_paper_code
        is_skill = bool(node.get("is_skill_test", inherited_skill_test))

        existing = db.get(SyllabusNode, full_id)
        if existing is None:
            existing = SyllabusNode(
                id=full_id,
                exam_id=exam_id,
                parent_id=parent_id,
                level=level,
                paper_code=paper_code,
                title=str(node["title"]),
                title_local=node.get("title_local"),
                order_index=idx,
                weightage=int(node.get("weightage", 5)),
                est_hours=float(node.get("est_hours", 4.0)),
                priority=str(node.get("priority", "moderate")),
                is_skill_test=is_skill,
            )
            db.add(existing)
        else:
            existing.parent_id = parent_id
            existing.level = level
            existing.paper_code = paper_code
            existing.title = str(node["title"])
            existing.title_local = node.get("title_local")
            existing.order_index = idx
            existing.weightage = int(node.get("weightage", 5))
            existing.est_hours = float(node.get("est_hours", 4.0))
            existing.priority = str(node.get("priority", "moderate"))
            existing.is_skill_test = is_skill

        count += 1
        children = node.get("children") or []
        if children:
            count += _upsert_syllabus_nodes(
                db=db,
                exam_id=exam_id,
                nodes=children,
                parent_id=full_id,
                inherited_paper_code=paper_code,
                inherited_skill_test=is_skill,
            )
    return count


def load_seed(db: Session, data_or_path: dict[str, Any] | str | Path) -> dict[str, int]:
    data = _load_seed_dict(data_or_path)
    exam_in = data.get("exam")
    if not isinstance(exam_in, dict) or not exam_in.get("id"):
        raise ValueError("Seed payload must include an 'exam' object with 'id'.")

    exam_id = str(exam_in["id"])
    exam = db.get(Exam, exam_id)
    config_json = exam_in.get("config") or exam_in.get("config_json") or {}
    prep_md = str(exam_in.get("prep_guide_markdown", ""))

    if exam is None:
        exam = Exam(
            id=exam_id,
            name=str(exam_in["name"]),
            code=str(exam_in.get("code", exam_id.upper())),
            is_active=bool(exam_in.get("is_active", False)),
            negative_marking=float(exam_in.get("negative_marking", 0.25)),
            total_written_marks=int(exam_in.get("total_written_marks", 400)),
            config_json=dict(config_json),
            prep_guide_markdown=prep_md,
        )
        db.add(exam)
    else:
        exam.name = str(exam_in["name"])
        exam.code = str(exam_in.get("code", exam.code))
        exam.negative_marking = float(exam_in.get("negative_marking", exam.negative_marking))
        exam.total_written_marks = int(exam_in.get("total_written_marks", exam.total_written_marks))
        exam.config_json = dict(config_json)
        if prep_md:
            exam.prep_guide_markdown = prep_md

    db.flush()

    active_exam = db.execute(select(Exam).where(Exam.is_active.is_(True))).scalars().first()
    if active_exam is None:
        exam.is_active = True
        db.flush()

    syllabus_count = _upsert_syllabus_nodes(db, exam_id, data.get("syllabus") or [])
    db.flush()

    all_nodes = list(
        db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == exam_id)).scalars().all()
    )
    nodes_by_id = {n.id: n for n in all_nodes}
    valid_node_ids = set(nodes_by_id.keys())

    unknown_topics: set[str] = set()

    def _resolve_topic(raw_topic: str | None) -> str | None:
        if not raw_topic:
            return None
        full = _prefix_topic(exam_id, str(raw_topic))
        if full not in valid_node_ids:
            unknown_topics.add(str(raw_topic))
            return None
        return full

    cards_in = data.get("cards") or []
    pyqs_in = data.get("pyqs") or []
    sources_in = data.get("source_profiles") or []
    resources_in = data.get("resources") or []

    resolved_card_topics: list[str] = []
    for c in cards_in:
        tid = _resolve_topic(c.get("topic_id"))
        if tid is None:
            unknown_topics.add(str(c.get("topic_id")))
        else:
            resolved_card_topics.append(tid)

    resolved_pyq_topics: list[str | None] = [_resolve_topic(p.get("topic_id")) for p in pyqs_in]
    resolved_src_topics: list[str | None] = [
        _resolve_topic(s.get("default_topic_id")) for s in sources_in
    ]
    resolved_res_nodes: list[str] = []
    for res in resources_in:
        nid = _resolve_topic(res.get("node_id") or res.get("topic_id"))
        if nid is None:
            unknown_topics.add(str(res.get("node_id") or res.get("topic_id")))
        else:
            resolved_res_nodes.append(nid)

    if unknown_topics:
        db.rollback()
        raise ValueError(
            f"Unknown topic_id(s) for exam '{exam_id}': {', '.join(sorted(unknown_topics))}"
        )

    existing_cards = {
        c.content_hash: c
        for c in db.execute(select(Card).where(Card.exam_id == exam_id)).scalars().all()
    }
    cards_upserted = 0
    for c, topic_id in zip(cards_in, resolved_card_topics):
        ctype = str(c["card_type"])
        front = str(c["front"])
        options = list(c["options"]) if c.get("options") is not None else None
        correct_idx = c.get("correct_option_index")
        back = str(c.get("back") or "")
        if ctype == "mcq" and not back and options and correct_idx is not None:
            back = str(options[int(correct_idx)])

        ch = content_hash(ctype, front, back)
        row = existing_cards.get(ch)
        if row is None:
            row = Card(
                exam_id=exam_id,
                topic_id=topic_id,
                card_type=ctype,
                front=front,
                back=back,
                options_json=options,
                correct_option_index=int(correct_idx) if correct_idx is not None else None,
                explanation=str(c.get("explanation") or ""),
                mnemonic_note=c.get("mnemonic_note"),
                is_current_affairs=bool(c.get("is_current_affairs", False)),
                event_month=c.get("event_month"),
                source_url=c.get("source_url"),
                source_ref=c.get("source_ref"),
                linked_static_card_ids=list(c.get("linked_static_card_ids") or []),
                tags_json=list(c.get("tags") or []),
                status="published",
                content_hash=ch,
            )
            db.add(row)
            existing_cards[ch] = row
        else:
            row.topic_id = topic_id
            row.front = front
            row.back = back
            row.options_json = options
            row.correct_option_index = int(correct_idx) if correct_idx is not None else None
            row.explanation = str(c.get("explanation") or "")
            row.mnemonic_note = c.get("mnemonic_note")
            row.is_current_affairs = bool(c.get("is_current_affairs", False))
            row.event_month = c.get("event_month")
            row.source_url = c.get("source_url")
            row.source_ref = c.get("source_ref")
            row.tags_json = list(c.get("tags") or [])
        cards_upserted += 1

    existing_pyqs = {
        p.content_hash: p
        for p in db.execute(select(Pyq).where(Pyq.exam_id == exam_id)).scalars().all()
    }
    pyqs_upserted = 0
    for p, topic_id in zip(pyqs_in, resolved_pyq_topics):
        qtext = str(p["question_text"])
        options = [str(o) for o in p["options"]]
        ch = content_hash(qtext, options)
        row = existing_pyqs.get(ch)
        if row is None:
            row = Pyq(
                exam_id=exam_id,
                topic_id=topic_id,
                year=int(p["year"]),
                paper_code=str(p["paper_code"]),
                subject=str(p.get("subject") or ""),
                question_text=qtext,
                options_json=options,
                correct_option_index=int(p["correct_option_index"]),
                explanation=str(p.get("explanation") or ""),
                source_note=p.get("source_note"),
                content_hash=ch,
            )
            db.add(row)
            existing_pyqs[ch] = row
        else:
            row.topic_id = topic_id
            row.year = int(p["year"])
            row.paper_code = str(p["paper_code"])
            row.subject = str(p.get("subject") or "")
            row.options_json = options
            row.correct_option_index = int(p["correct_option_index"])
            row.explanation = str(p.get("explanation") or "")
            row.source_note = p.get("source_note")
        pyqs_upserted += 1

    existing_sources = {
        s.name: s
        for s in db.execute(
            select(SourceProfile).where(SourceProfile.exam_id == exam_id)
        ).scalars().all()
    }
    sources_upserted = 0
    for s, topic_id in zip(sources_in, resolved_src_topics):
        name = str(s["name"])
        row = existing_sources.get(name)
        if row is None:
            row = SourceProfile(
                exam_id=exam_id,
                name=name,
                source_type=str(s["source_type"]),
                url_or_query=str(s["url_or_query"]),
                default_topic_id=topic_id,
                is_current_affairs=bool(s.get("is_current_affairs", True)),
                enabled=bool(s.get("enabled", True)),
            )
            db.add(row)
            existing_sources[name] = row
        else:
            row.source_type = str(s["source_type"])
            row.url_or_query = str(s["url_or_query"])
            row.default_topic_id = topic_id
            row.is_current_affairs = bool(s.get("is_current_affairs", True))
            row.enabled = bool(s.get("enabled", True))
        sources_upserted += 1

    existing_resources = {
        r.content_hash: r
        for r in db.execute(
            select(StudyResource).where(StudyResource.exam_id == exam_id)
        )
        .scalars()
        .all()
    }
    resources_upserted = 0
    for idx, (res, node_id) in enumerate(zip(resources_in, resolved_res_nodes)):
        rtype = str(res["resource_type"])
        title = str(res["title"]).strip()
        url_val = str(res["url"]).strip() if res.get("url") else None
        key_part = (url_val or title).strip().lower()
        ch = content_hash("curated", node_id, rtype, key_part)
        node_obj = nodes_by_id.get(node_id)
        paper_code = res.get("paper_code") or (node_obj.paper_code if node_obj else None)
        row = existing_resources.get(ch)
        if row is None:
            row = StudyResource(
                exam_id=exam_id,
                node_id=node_id,
                paper_code=paper_code,
                title=title,
                resource_type=rtype,
                url=url_val,
                author_or_source=str(res.get("author_or_source") or ""),
                description=str(res.get("description") or ""),
                community_note=res.get("community_note"),
                language=str(res.get("language") or "English"),
                cost=str(res.get("cost") or "free"),
                difficulty=str(res.get("difficulty") or "all"),
                tags_json=list(res.get("tags") or []),
                is_curated=True,
                is_verified=bool(res.get("is_verified", True)),
                verified_meta_json=res.get("verified_meta"),
                order_index=int(res.get("order_index", idx)),
                content_hash=ch,
            )
            db.add(row)
            existing_resources[ch] = row
        else:
            row.node_id = node_id
            row.paper_code = paper_code
            row.title = title
            row.resource_type = rtype
            row.url = url_val
            row.author_or_source = str(res.get("author_or_source") or "")
            row.description = str(res.get("description") or "")
            row.community_note = res.get("community_note")
            row.language = str(res.get("language") or "English")
            row.cost = str(res.get("cost") or "free")
            row.difficulty = str(res.get("difficulty") or "all")
            row.tags_json = list(res.get("tags") or [])
            row.is_curated = True
            row.is_verified = bool(res.get("is_verified", True))
            row.verified_meta_json = res.get("verified_meta")
            row.order_index = int(res.get("order_index", idx))
        resources_upserted += 1

    db.commit()
    return {
        "exams": 1,
        "syllabus_nodes": syllabus_count,
        "cards": cards_upserted,
        "pyqs": pyqs_upserted,
        "source_profiles": sources_upserted,
        "study_resources": resources_upserted,
    }
