from __future__ import annotations

from collections import Counter
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.models import StudyResource, SyllabusNode
from backend.seed import load_seed

SEED_PATH = Path(__file__).resolve().parent.parent.parent / "seeds" / "opsc_aso.json"


def test_seeded_resources_cover_all_papers_and_subjects(db: Session) -> None:
    rows = list(
        db.execute(select(StudyResource).where(StudyResource.exam_id == "opsc-aso"))
        .scalars()
        .all()
    )
    assert len(rows) >= 100

    # All curated entries must be verified and have verification metadata recorded
    for r in rows:
        assert r.is_curated is True
        assert r.is_verified is True
        assert r.verified_meta_json is not None
        assert r.verified_meta_json.get("checked_at")

    # All 4 papers covered
    papers = Counter(r.paper_code for r in rows)
    for code in ("paper_1", "paper_2", "paper_3", "paper_4"):
        assert papers[code] >= 15, f"Expected >= 15 resources for {code}, got {papers[code]}"

    # All 16 subjects covered (direct + child topic resources)
    nodes = {
        n.id: n
        for n in db.execute(select(SyllabusNode).where(SyllabusNode.exam_id == "opsc-aso"))
        .scalars()
        .all()
    }
    subj_counts: Counter[str] = Counter()
    for r in rows:
        node = nodes[r.node_id]
        if node.level == "subject":
            subj_counts[node.id] += 1
        elif node.level == "topic" and node.parent_id:
            subj_counts[node.parent_id] += 1

    all_subjects = [n.id for n in nodes.values() if n.level == "subject"]
    assert len(all_subjects) == 16
    for s in all_subjects:
        assert subj_counts[s] >= 3, f"Subject {s} has only {subj_counts[s]} resources"


def test_resources_hierarchy_and_syllabus_counts(learner_client: TestClient) -> None:
    # Syllabus tree exposes rolled-up resource_count
    syl_res = learner_client.get("/api/syllabus")
    assert syl_res.status_code == 200
    tree = syl_res.json()
    assert sum(p["resource_count"] for p in tree) >= 100

    # Filtering by specific Odia Error Correction topic returns direct + inherited parent subject resources
    res = learner_client.get("/api/resources", params={"node_id": "opsc-aso:p3-odia-err"})
    assert res.status_code == 200
    data = res.json()
    items = data["items"]
    assert len(items) >= 5
    direct = [i for i in items if i["is_direct_match"]]
    inherited = [i for i in items if not i["is_direct_match"]]
    assert len(direct) >= 1
    assert len(inherited) >= 3
    assert any("ଅଶୁଦ୍ଧି" in i["title"] or "ସାରସ୍ୱତ" in i["title"] for i in direct)
    assert any("ମାଧ୍ୟମିକ" in i["title"] or "Laxmidhar" in i["author_or_source"] for i in inherited)

    # Short unprefixed node_id works identically
    short_res = learner_client.get("/api/resources", params={"node_id": "p3-odia-err"})
    assert short_res.status_code == 200
    assert len(short_res.json()["items"]) == len(items)


def test_learner_custom_resource_crud_and_curated_protection(
    learner_client: TestClient, admin_client: TestClient, db: Session
) -> None:
    # 1. Learner adds custom resource
    create_res = learner_client.post(
        "/api/resources",
        json={
            "node_id": "p1-polity-fr",
            "title": "My Personal Fundamental Rights Mnemonic Sheet",
            "resource_type": "personal_note",
            "url": "https://example.org/fr-notes",
            "author_or_source": "Self Notes",
            "description": "Quick Art 14-32 summary table",
            "language": "English",
            "cost": "free",
            "difficulty": "revision",
            "tags": ["polity", "mnemonics"],
            "user_notes": "Revise before every Sunday mock",
            "user_rating": 5,
            "is_bookmarked": True,
        },
    )
    assert create_res.status_code == 201
    created = create_res.json()
    assert created["is_curated"] is False
    assert created["paper_code"] == "paper_1"
    assert created["node_id"] == "opsc-aso:p1-polity-fr"
    assert created["is_bookmarked"] is True
    assert created["user_rating"] == 5

    # 2. Duplicate returns 409
    dup_res = learner_client.post(
        "/api/resources",
        json={
            "node_id": "opsc-aso:p1-polity-fr",
            "title": "Duplicate Attempt",
            "resource_type": "personal_note",
            "url": "https://example.org/fr-notes",
        },
    )
    assert dup_res.status_code == 409

    # 3. Learner can edit core + personal fields on their own resource
    edit_res = learner_client.patch(
        f"/api/resources/{created['id']}",
        json={
            "title": "Updated Fundamental Rights Sheet",
            "is_completed": True,
            "user_notes": "Updated with Art 32 writs",
        },
    )
    assert edit_res.status_code == 200
    assert edit_res.json()["title"] == "Updated Fundamental Rights Sheet"
    assert edit_res.json()["is_completed"] is True

    # 4. Learner can bookmark, mark studied, rate & annotate a CURATED resource
    curated = (
        db.execute(
            select(StudyResource).where(
                StudyResource.exam_id == "opsc-aso", StudyResource.is_curated.is_(True)
            )
        )
        .scalars()
        .first()
    )
    assert curated is not None
    note_res = learner_client.patch(
        f"/api/resources/{curated.id}",
        json={
            "is_bookmarked": True,
            "is_completed": True,
            "user_notes": "Great chapter summary at 14:20",
            "user_rating": 4,
        },
    )
    assert note_res.status_code == 200
    assert note_res.json()["is_bookmarked"] is True
    assert note_res.json()["user_notes"] == "Great chapter summary at 14:20"

    # 5. Idempotent re-seed MUST preserve user annotations on curated resource AND preserve custom resource
    load_seed(db, SEED_PATH)
    db.expire_all()
    curated_after = db.get(StudyResource, curated.id)
    assert curated_after is not None
    assert curated_after.is_bookmarked is True
    assert curated_after.is_completed is True
    assert curated_after.user_notes == "Great chapter summary at 14:20"
    assert db.get(StudyResource, created["id"]) is not None

    # 6. Learner CANNOT overwrite title or delete a curated resource (403)
    forbid_edit = learner_client.patch(
        f"/api/resources/{curated.id}", json={"title": "Hacked Title"}
    )
    assert forbid_edit.status_code == 403
    forbid_del = learner_client.delete(f"/api/resources/{curated.id}")
    assert forbid_del.status_code == 403

    # 7. Learner CAN delete their own custom resource
    del_own = learner_client.delete(f"/api/resources/{created['id']}")
    assert del_own.status_code == 200
    assert del_own.json()["deleted"] is True

    # 8. Admin CAN edit curated resource title
    admin_edit = admin_client.patch(
        f"/api/resources/{curated.id}", json={"description": "Admin refined note"}
    )
    assert admin_edit.status_code == 200
    assert admin_edit.json()["description"] == "Admin refined note"


def test_check_url_ssrf_guard_and_oembed_autofill(learner_client: TestClient) -> None:
    # SSRF & disallowed scheme checks
    for bad_url in (
        "http://127.0.0.1:8000/api/health",
        "http://localhost/admin",
        "http://169.254.169.254/latest/meta-data/",
        "http://10.0.0.1/secret",
        "file:///etc/passwd",
        "javascript:alert(1)",
    ):
        res = learner_client.post("/api/resources/check-url", json={"url": bad_url})
        assert res.status_code == 400, f"Expected 400 for {bad_url}, got {res.status_code}"

    # Mocked YouTube oEmbed response
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "title": "OPSC ASO Odia Grammar Marathon",
        "author_name": "Laxmidhar Sir",
    }

    with (
        patch("backend.services.url_checker.socket.getaddrinfo", return_value=[(2, 1, 6, "", ("142.250.190.14", 0))]),
        patch("backend.services.url_checker.httpx.Client") as mock_client_cls,
    ):
        mock_client = mock_client_cls.return_value.__enter__.return_value
        mock_client.get.return_value = mock_resp

        ok_res = learner_client.post(
            "/api/resources/check-url",
            json={"url": "https://www.youtube.com/watch?v=K7Zg33J0xfM"},
        )
        assert ok_res.status_code == 200
        body = ok_res.json()
        assert body["reachable"] is True
        assert body["http_status"] == 200
        assert body["detected_type"] == "youtube_video"
        assert body["suggested_title"] == "OPSC ASO Odia Grammar Marathon"
        assert body["suggested_author"] == "Laxmidhar Sir"
        assert body["verified_meta"]["method"] == "youtube_oembed"


def test_production_requirements_cover_all_top_level_backend_imports() -> None:
    """Prevent Vercel FUNCTION_INVOCATION_FAILED from missing packages in root requirements.txt."""
    import ast
    import re
    import sys

    repo_root = Path(__file__).resolve().parent.parent.parent
    req_lines = (repo_root / "requirements.txt").read_text(encoding="utf-8").splitlines()
    declared = set()
    for line in req_lines:
        clean = line.strip()
        if not clean or clean.startswith("#"):
            continue
        pkg = re.split(r"[<>=!~;\[\s]", clean, maxsplit=1)[0].lower().replace("-", "_")
        if pkg:
            declared.add(pkg)

    stdlib = sys.stdlib_module_names
    missing: list[str] = []
    scan_files = list((repo_root / "api").rglob("*.py")) + [
        p for p in (repo_root / "backend").rglob("*.py") if "tests" not in p.parts
    ]
    for path in scan_files:
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        # Inspect top-level module statements (import-time cold-start dependencies)
        for node in tree.body:
            if isinstance(node, ast.Import):
                for alias in node.names:
                    top = alias.name.split(".")[0].lower()
                    if top not in stdlib and top != "backend" and top not in declared:
                        missing.append(f"{top} (in {path.relative_to(repo_root)})")
            elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                top = node.module.split(".")[0].lower()
                if top not in stdlib and top != "backend" and top not in declared:
                    missing.append(f"{top} (in {path.relative_to(repo_root)})")

    assert missing == [], f"Missing production dependencies in requirements.txt: {missing}"
