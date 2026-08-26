from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

def load_public_key(pem: str):
    return serialization.load_pem_public_key(
        pem.encode(),
        backend=default_backend()
    )

def is_valid_public_key(pem: str) -> bool:
    try:
        load_public_key(pem)
        return True
    except Exception:
        return False
