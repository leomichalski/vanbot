#!/usr/bin/env python3
"""Encrypt and decrypt .env / .env.enc files using only Python's standard library.

Uses PBKDF2-HMAC-SHA256 for key derivation, HMAC-SHA256 in counter mode for
encryption, and Encrypt-then-MAC (HMAC-SHA256) for integrity and wrong-password
detection.
"""

from __future__ import annotations

import argparse
import base64
import binascii
import getpass
import hashlib
import hmac
import os
import secrets
import struct
import sys
from pathlib import Path

MAGIC = b"ENV1"
SALT_LEN = 16
NONCE_LEN = 16
TAG_LEN = 32
PBKDF2_ITERATIONS = 600_000


def _derive_keys(password: str, salt: bytes) -> tuple[bytes, bytes]:
    """Derive separate 32-byte encryption and MAC keys from password and salt."""
    derived = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PBKDF2_ITERATIONS,
        dklen=64,
    )
    return derived[:32], derived[32:]


def _xor_keystream(data: bytes, enc_key: bytes, nonce: bytes) -> bytes:
    """XOR data with an HMAC-SHA256 counter-mode keystream."""
    out = bytearray(len(data))
    block_size = 32
    for counter, offset in enumerate(range(0, len(data), block_size)):
        chunk = data[offset : offset + block_size]
        keystream_block = hmac.new(
            enc_key,
            nonce + struct.pack(">Q", counter),
            hashlib.sha256,
        ).digest()
        for i, byte in enumerate(chunk):
            out[offset + i] = byte ^ keystream_block[i]
    return bytes(out)


def encrypt_bytes(plaintext: bytes, password: str) -> bytes:
    """Encrypt plaintext bytes and return base64-encoded authenticated payload."""
    salt = secrets.token_bytes(SALT_LEN)
    nonce = secrets.token_bytes(NONCE_LEN)
    enc_key, mac_key = _derive_keys(password, salt)

    ciphertext = _xor_keystream(plaintext, enc_key, nonce)
    tag = hmac.new(
        mac_key,
        MAGIC + salt + nonce + ciphertext,
        hashlib.sha256,
    ).digest()

    payload = MAGIC + salt + nonce + tag + ciphertext
    return base64.b64encode(payload) + b"\n"


def decrypt_bytes(encoded: bytes, password: str) -> bytes:
    """Decrypt base64-encoded payload and verify its authentication tag."""
    try:
        raw = base64.b64decode(encoded.strip(), validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("Invalid encrypted file format (not valid base64).") from exc

    header_len = len(MAGIC) + SALT_LEN + NONCE_LEN + TAG_LEN
    if len(raw) < header_len or raw[: len(MAGIC)] != MAGIC:
        raise ValueError("Invalid or unsupported encrypted file header.")

    pos = len(MAGIC)
    salt = raw[pos : pos + SALT_LEN]
    pos += SALT_LEN
    nonce = raw[pos : pos + NONCE_LEN]
    pos += NONCE_LEN
    tag = raw[pos : pos + TAG_LEN]
    pos += TAG_LEN
    ciphertext = raw[pos:]

    enc_key, mac_key = _derive_keys(password, salt)
    expected_tag = hmac.new(
        mac_key,
        MAGIC + salt + nonce + ciphertext,
        hashlib.sha256,
    ).digest()

    if not hmac.compare_digest(tag, expected_tag):
        raise ValueError("Decryption failed: wrong password or corrupted file.")

    return _xor_keystream(ciphertext, enc_key, nonce)


def _prompt_password(confirm: bool) -> str:
    """Prompt the user for a password without echoing it to the terminal."""
    password = getpass.getpass("Password: ")
    if not password:
        raise ValueError("Password cannot be empty.")

    if confirm:
        confirm_password = getpass.getpass("Confirm password: ")
        if password != confirm_password:
            raise ValueError("Passwords do not match.")

    return password


def _write_file(path: Path, data: bytes, restricted: bool = False) -> None:
    """Write bytes to path, applying 0o600 permissions if restricted is True."""
    if restricted:
        fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        try:
            f = os.fdopen(fd, "wb")
        except Exception:
            os.close(fd)
            raise
        with f:
            f.write(data)
        os.chmod(path, 0o600)
    else:
        path.write_bytes(data)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Encrypt or decrypt a .env / .env.enc file using a password.",
    )
    parser.add_argument(
        "mode",
        choices=["encrypt", "decrypt"],
        help="Operation mode: 'encrypt' (.env -> .env.enc) or 'decrypt' (.env.enc -> .env).",
    )
    parser.add_argument(
        "-i",
        "--input",
        type=Path,
        default=None,
        help="Input file path (default: .env for encrypt, .env.enc for decrypt).",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output file path (default: .env.enc for encrypt, .env for decrypt).",
    )
    parser.add_argument(
        "-f",
        "--force",
        action="store_true",
        help="Overwrite the output file without asking for confirmation.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.mode == "encrypt":
        input_path = args.input or Path(".env")
        output_path = args.output or Path(".env.enc")
    else:
        input_path = args.input or Path(".env.enc")
        output_path = args.output or Path(".env")

    if not input_path.is_file():
        print(f"Error: input file '{input_path}' not found.", file=sys.stderr)
        return 1

    if output_path.exists() and not args.force:
        try:
            answer = input(f"Output file '{output_path}' already exists. Overwrite? [y/N]: ")
        except (KeyboardInterrupt, EOFError):
            print("\nAborted.", file=sys.stderr)
            return 1
        if answer.strip().lower() not in {"y", "yes"}:
            print("Aborted.")
            return 1

    try:
        password = _prompt_password(confirm=(args.mode == "encrypt"))
    except (KeyboardInterrupt, EOFError):
        print("\nAborted.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    data = input_path.read_bytes()

    try:
        if args.mode == "encrypt":
            result = encrypt_bytes(data, password)
            _write_file(output_path, result, restricted=False)
            print(f"Encrypted '{input_path}' -> '{output_path}'")
        else:
            result = decrypt_bytes(data, password)
            _write_file(output_path, result, restricted=True)
            print(f"Decrypted '{input_path}' -> '{output_path}'")
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

