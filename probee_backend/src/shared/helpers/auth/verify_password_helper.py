import bcrypt

# Hash de una clave aleatoria: se compara cuando el usuario no existe para que la
# respuesta tarde lo mismo y no revele qué correos están registrados.
_DUMMY_HASH = bcrypt.hashpw(b"probee-dummy-password", bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str | None) -> bool:
    candidate_hash = password_hash or _DUMMY_HASH
    try:
        matches = bcrypt.checkpw(password.encode("utf-8"), candidate_hash.encode("utf-8"))
    except ValueError:
        return False
    return matches and password_hash is not None
