class ServiceUnavailableException(Exception):
    def __init__(self, message: str = "El servicio no está disponible. Intenta de nuevo"):
        self.message = message

        super().__init__(message)
