from enum import Enum


class Status(Enum):
    CREATED = "created"
    PROCESSING = "processing"
    SUCCESS = "success"
    CANCELED = "canceled"


class ProviderStatus(Enum):
    CREATED = "created"
    COMPLETED = "completed"
    CANCELED = "canceled"
