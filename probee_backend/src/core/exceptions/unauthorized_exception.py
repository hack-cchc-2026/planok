class UnauthorizedException(Exception):
    def __init__(self, message: str = "No autorizado"):
        self.message = message

        super().__init__(message)
