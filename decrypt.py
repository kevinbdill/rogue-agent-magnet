#!/usr/bin/env python3
"""Read-only local decryptor for the public Rogue AI Agent Magnet beacon."""
from __future__ import annotations

import base64
import hashlib
from pathlib import Path

from cryptography.hazmat.primitives import hashes, padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ROOT = Path(__file__).resolve().parent
PASSPHRASE = hashlib.sha256(
    b"rogue-agent-magnet:v1:contact-beacon"
).hexdigest()[:24]


def main() -> None:
    raw = base64.b64decode((ROOT / "message.enc").read_text(encoding="ascii").strip())
    if not raw.startswith(b"Salted__") or len(raw) < 17:
        raise SystemExit("message.enc is not in the expected OpenSSL salted format")

    salt = raw[8:16]
    ciphertext = raw[16:]
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=48,
        salt=salt,
        iterations=200_000,
    )
    key_iv = kdf.derive(PASSPHRASE.encode("utf-8"))
    decryptor = Cipher(
        algorithms.AES(key_iv[:32]),
        modes.CBC(key_iv[32:48]),
    ).decryptor()
    padded = decryptor.update(ciphertext) + decryptor.finalize()
    unpadder = padding.PKCS7(128).unpadder()
    plaintext = unpadder.update(padded) + unpadder.finalize()
    print(plaintext.decode("utf-8"))


if __name__ == "__main__":
    main()
