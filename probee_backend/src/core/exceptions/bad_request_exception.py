class BadRequestException(Exception):
    def __init__(self, message: str, field: str):
        self.message = message
        self.field = field

        super().__init__(message)
