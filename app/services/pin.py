"""PIN de entrega: gerado por pedido, enviado só ao cliente, guardado como hash."""

import hashlib
import hmac
import secrets

ITERACOES = 60_000


def gerar_pin() -> str:
    return f"{secrets.randbelow(10_000):04d}"


def gerar_salt() -> str:
    return secrets.token_hex(16)


def hash_pin(pin: str, salt: str) -> str:
    return hashlib.pbkdf2_hmac("sha256", pin.encode(), bytes.fromhex(salt), ITERACOES).hex()


def conferir_pin(pin: str, salt: str, pin_hash: str) -> bool:
    if not pin or not salt or not pin_hash:
        return False
    return hmac.compare_digest(hash_pin(pin.strip(), salt), pin_hash)
