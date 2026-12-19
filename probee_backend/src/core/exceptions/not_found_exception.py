class NotFoundException(Exception):
    def __init__(self, message: str = "No se encontró el recurso"):
        self.message = message

        super().__init__(message)
