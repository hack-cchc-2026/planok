class BadRequestException(Exception):
    def __init__(self, message: str = "La solicitud no es válida", field: str | None = None):
        self.message = message
        self.field = field
        super().__init__(message)
