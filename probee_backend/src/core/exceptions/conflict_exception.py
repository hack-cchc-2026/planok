class ConflictException(Exception):
    def __init__(self, message: str = "El recurso ya existe", field: str | None = None):
        self.message = message
        self.field = field
        super().__init__(message)
