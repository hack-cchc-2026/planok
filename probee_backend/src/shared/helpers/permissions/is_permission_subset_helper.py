from collections.abc import Mapping, Iterable


def is_permission_subset(
    requested: Mapping[str, Iterable[str]],
    held: Mapping[str, Iterable[str]],
) -> bool:
    """True si cada permiso pedido está también entre los permisos que se tienen."""
    return all(
        set(actions) <= set(held.get(module, []))
        for module, actions in requested.items()
    )
