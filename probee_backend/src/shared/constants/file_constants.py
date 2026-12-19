from src.shared.enums.file_kind_enum import FileKind

IMAGE_KINDS = frozenset({FileKind.JPEG, FileKind.PNG, FileKind.WEBP, FileKind.GIF})
DRAWING_KINDS = frozenset({FileKind.DWG, FileKind.DXF})
DOCUMENT_KINDS = frozenset({*IMAGE_KINDS, FileKind.PDF, *DRAWING_KINDS})

CONTENT_TYPES: dict[FileKind, str] = {
    FileKind.JPEG: "image/jpeg",
    FileKind.PNG: "image/png",
    FileKind.WEBP: "image/webp",
    FileKind.GIF: "image/gif",
    FileKind.PDF: "application/pdf",
    FileKind.DWG: "image/vnd.dwg",
    FileKind.DXF: "image/vnd.dxf",
}

MAX_PHOTO_BYTES = 10 * 1024 * 1024
MAX_DOCUMENT_BYTES = 25 * 1024 * 1024
MAX_FILENAME_LENGTH = 120
MAX_DESCRIPTION_LENGTH = 300
SIGNED_URL_SECONDS = 3600

# Límites de Bedrock Converse para adjuntar el archivo al modelo.
MAX_MODEL_IMAGE_BYTES = 3_750_000
MAX_MODEL_DOCUMENT_BYTES = 4_500_000

UNSUPPORTED_FILE_MESSAGE = "El archivo no es compatible. Usa fotos (JPG, PNG, WEBP), PDF o planos DWG o DXF"
UNSUPPORTED_PHOTO_MESSAGE = "La foto debe ser JPG, PNG o WEBP"
FILE_TOO_LARGE_MESSAGE = "El archivo es demasiado grande"
