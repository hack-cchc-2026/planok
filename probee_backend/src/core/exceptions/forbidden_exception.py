class ForbiddenException(Exception):
    def __init__(self, message: str = "No tienes permiso para esta acción"):
        self.message = message

        super().__init__(message)
