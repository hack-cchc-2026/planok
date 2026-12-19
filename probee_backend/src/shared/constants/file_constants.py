from src.shared.enums.file_kind_enum import FileKind

IMAGE_KINDS = frozenset({FileKind.JPEG, FileKind.PNG, FileKind.WEBP, FileKind.GIF})
DRAWING_KINDS = frozenset({FileKind.DWG, FileKind.DXF})
VIDEO_KINDS = frozenset({FileKind.MP4, FileKind.MOV, FileKind.WEBM})
AUDIO_KINDS = frozenset({FileKind.M4A, FileKind.MP3, FileKind.WAV, FileKind.OGG})
MEDIA_KINDS = VIDEO_KINDS | AUDIO_KINDS
DOCUMENT_KINDS = frozenset({*IMAGE_KINDS, FileKind.PDF, *DRAWING_KINDS})
# Documentos de un proyecto que se pueden importar: además, planillas Excel (presupuesto y Gantt).
PROJECT_DOCUMENT_KINDS = frozenset({*DOCUMENT_KINDS, FileKind.XLSX})

CONTENT_TYPES: dict[FileKind, str] = {
    FileKind.JPEG: "image/jpeg",
    FileKind.PNG: "image/png",
    FileKind.WEBP: "image/webp",
    FileKind.GIF: "image/gif",
    FileKind.PDF: "application/pdf",
    FileKind.XLSX: "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    FileKind.DWG: "image/vnd.dwg",
    FileKind.DXF: "image/vnd.dxf",
    FileKind.MP4: "video/mp4",
    FileKind.MOV: "video/quicktime",
    FileKind.WEBM: "video/webm",
    FileKind.M4A: "audio/mp4",
    FileKind.MP3: "audio/mpeg",
    FileKind.WAV: "audio/wav",
    FileKind.OGG: "audio/ogg",
}

MAX_PHOTO_BYTES = 10 * 1024 * 1024
MAX_DOCUMENT_BYTES = 25 * 1024 * 1024
MAX_VIDEO_BYTES = 40 * 1024 * 1024
MAX_AUDIO_BYTES = 15 * 1024 * 1024
MAX_MEDIA_PER_EVIDENCE = 5
MAX_FILENAME_LENGTH = 120
MAX_DESCRIPTION_LENGTH = 300
SIGNED_URL_SECONDS = 3600

# Límites de Bedrock Converse para adjuntar el archivo al modelo.
MAX_MODEL_IMAGE_BYTES = 3_750_000
MAX_MODEL_DOCUMENT_BYTES = 4_500_000

UNSUPPORTED_FILE_MESSAGE = "El archivo no es compatible. Usa fotos (JPG, PNG, WEBP), PDF o planos DWG o DXF"
UNSUPPORTED_PROJECT_DOCUMENT_MESSAGE = "El archivo no es compatible. Usa planillas Excel (XLSX), PDF, fotos o planos DWG o DXF"
UNSUPPORTED_MEDIA_MESSAGE = "El archivo debe ser una foto (JPG, PNG, WEBP), un video (MP4, MOV, WEBM) o un audio (M4A, MP3, WAV, OGG)"
UNSUPPORTED_EVIDENCE_MEDIA_MESSAGE = "El adjunto debe ser un video (MP4, MOV, WEBM) o un audio (M4A, MP3, WAV, OGG)"
UNSUPPORTED_PHOTO_MESSAGE = "La foto debe ser JPG, PNG o WEBP"
FILE_TOO_LARGE_MESSAGE = "El archivo es demasiado grande"
