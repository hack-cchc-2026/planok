class ConflictException(Exception):
    def __init__(self, message: str = "La operación entra en conflicto con el estado actual"):
        self.message = message
        super().__init__(message)
