"""ST1 Adapter · Hành động: dùng lại product.act."""
from product.act import MAX_ATTEMPTS, execute, idempotency_key

__all__ = ["MAX_ATTEMPTS", "execute", "idempotency_key"]
