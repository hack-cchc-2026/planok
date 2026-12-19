from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from src.core.exceptions.conflict_exception import ConflictException
from src.core.exceptions.not_found_exception import NotFoundException
from src.core.guards.tests.role_headers_support import principal_for
from src.modules.evidence.services.attach_evidence_media_service import AttachEvidenceMediaService, MediaAttachment

ACTOR = principal_for("auditor", "Nico")
NOW = datetime(2026, 12, 19, 12, 0, tzinfo=timezone.utc)


def build_evidence_model() -> SimpleNamespace:
    return SimpleNamespace(id="E5", auditor="Nico", status="pendiente", media=[])


def build_video_file() -> SimpleNamespace:
    return SimpleNamespace(
        id="f1",
        category="evidence_media",
        kind="mp4",
        filename="avance.mp4",
        size_bytes=1024,
        sha256="abc",
        summary={},
    )


def build_service(evidence: SimpleNamespace | None, project_status: str = "activo"):
    find_evidence = AsyncMock()
    find_evidence.execute.return_value = evidence
    find_project = AsyncMock()
    find_project.execute.return_value = SimpleNamespace(id="p2", status=project_status)
    find_file = AsyncMock()
    find_file.execute.return_value = build_video_file()
    add_media = AsyncMock()
    add_media.execute.side_effect = lambda model, items: SimpleNamespace(**{**vars(model), "media": items})
    service = AttachEvidenceMediaService(find_evidence, find_project, find_file, add_media)

    return service, find_evidence, add_media


class TestAttachEvidenceMediaService:
    @pytest.mark.unit
    async def test_attaches_the_media_to_the_evidence_of_the_given_project(self):
        service, find_evidence, add_media = build_service(build_evidence_model())

        evidence = await service.execute(ACTOR, "p2", "E5", [MediaAttachment("f1")], NOW)

        find_evidence.execute.assert_awaited_once_with(ACTOR.tenant_id, "p2", "E5")
        [media] = evidence.media
        assert (media.project_id, media.evidence_id, media.media_type) == ("p2", "E5", "video")

    @pytest.mark.unit
    async def test_an_evidence_of_another_project_is_not_found(self):
        service, _, add_media = build_service(None)

        with pytest.raises(NotFoundException):
            await service.execute(ACTOR, "p2", "E5", [MediaAttachment("f1")], NOW)

        add_media.execute.assert_not_awaited()

    @pytest.mark.unit
    async def test_an_archived_project_does_not_take_new_media(self):
        service, find_evidence, add_media = build_service(build_evidence_model(), project_status="archivado")

        with pytest.raises(ConflictException):
            await service.execute(ACTOR, "p2", "E5", ["f1"], NOW)

        find_evidence.execute.assert_not_awaited()
        add_media.execute.assert_not_awaited()
