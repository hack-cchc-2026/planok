from collections.abc import Iterable

from src.shared.constants.module_catalog_constants import MODULE_CATALOG
from src.shared.schemas.tenant_schemas import ModuleActionSchema, ModuleCatalogItemSchema


def build_module_catalog(enabled_modules: Iterable[str] | None = None) -> list[ModuleCatalogItemSchema]:
    """Catálogo completo, o solo los módulos habilitados si se indican."""
    enabled = None if enabled_modules is None else set(enabled_modules)
    return [
        ModuleCatalogItemSchema(
            module=module.value,
            label=entry["label"],
            description=entry["description"],
            actions=[
                ModuleActionSchema(action=action.value, label=label)
                for action, label in entry["actions"].items()
            ],
        )
        for module, entry in MODULE_CATALOG.items()
        if enabled is None or module.value in enabled
    ]
