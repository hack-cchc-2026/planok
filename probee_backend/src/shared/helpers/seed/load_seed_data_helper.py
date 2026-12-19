import json
from pathlib import Path

from src.shared.constants.seed_constants import SEED_DIR
from src.shared.helpers.seed.apply_seed_flags_helper import apply_seed_flags
from src.shared.schemas.evidence_schema import EvidenceSchema
from src.shared.schemas.project_schema import ProjectSchema
from src.shared.schemas.seed_data_schema import SeedDataSchema
from src.shared.schemas.work_item_schema import WorkItemSchema
from src.shared.schemas.zone_schema import ZoneSchema


def load_seed_data(seed_dir: Path = SEED_DIR) -> SeedDataSchema:
    project_data = json.loads((seed_dir / "project.json").read_text(encoding="utf-8"))
    zones_data = json.loads((seed_dir / "zones.json").read_text(encoding="utf-8"))
    work_items_data = json.loads((seed_dir / "work_items.json").read_text(encoding="utf-8"))
    evidences_data = json.loads((seed_dir / "evidences.json").read_text(encoding="utf-8"))

    project = ProjectSchema.model_validate(project_data)
    evidences = [EvidenceSchema.model_validate(item) for item in evidences_data]

    return SeedDataSchema(
        project=project,
        zones=[ZoneSchema.model_validate(item) for item in zones_data],
        work_items=[WorkItemSchema.model_validate(item) for item in work_items_data],
        evidences=apply_seed_flags(evidences, project),
    )
