"""Hash utilities for diploma data — keccak256 compatible with Solidity."""

import re

from web3 import Web3


def generate_diploma_hash(diploma_number: str, university_code: str) -> bytes:
    """Generate a unique keccak256 hash for a diploma.

    Uses Web3.solidity_keccak to match Solidity's
    keccak256(abi.encodePacked(diploma_number, university_code)).
    Inputs are normalized: stripped and uppercased.

    Returns:
        Raw bytes32.
    """
    diploma_number = diploma_number.strip().upper()
    university_code = university_code.strip().upper()
    return Web3.solidity_keccak(
        ["string", "string"], [diploma_number, university_code]
    )


def hash_to_hex(hash_bytes: bytes) -> str:
    """Convert bytes32 to hex string with 0x prefix."""
    return "0x" + hash_bytes.hex()


def hex_to_hash(hex_string: str) -> bytes:
    """Convert hex string (with or without 0x prefix) to bytes32."""
    if hex_string.startswith("0x") or hex_string.startswith("0X"):
        hex_string = hex_string[2:]
    return bytes.fromhex(hex_string)


def validate_diploma_number(diploma_number: str) -> bool:
    """Validate diploma number format: XX 0000000 (2 uppercase letters, space, 7 digits)."""
    return bool(re.match(r"^[A-Z]{2}\s\d{7}$", diploma_number))


def normalize_diploma_number(diploma_number: str) -> str:
    """Strip whitespace and uppercase letters."""
    return diploma_number.strip().upper()


def build_diploma_metadata(
    diploma_number: str,
    diploma_serial: str,
    student_full_name: str,
    student_pin: str,
    degree: str,
    education_form: str,
    speciality: str,
    faculty: str,
    graduation_year: int,
    gpa: str | None,
    university_code: str,
    university_name: str,
) -> dict:
    """Build the metadata dictionary that will be stored on IPFS."""
    return {
        "diploma_number": diploma_number,
        "diploma_serial": diploma_serial,
        "student_full_name": student_full_name,
        "student_pin": student_pin,
        "degree": degree,
        "education_form": education_form,
        "speciality": speciality,
        "faculty": faculty,
        "graduation_year": graduation_year,
        "gpa": gpa,
        "university_code": university_code,
        "university_name": university_name,
    }


# ─── Backward-compatible aliases ─────────────────────────────

def compute_diploma_hash(
    diploma_number: str, student_pin: str, university_code: str
) -> bytes:
    """Legacy 3-arg hash — combines all three into one keccak."""
    packed = f"{diploma_number}:{student_pin}:{university_code}"
    return Web3.keccak(text=packed)


def compute_diploma_hash_hex(
    diploma_number: str, student_pin: str, university_code: str
) -> str:
    """Legacy 3-arg hash returning hex string."""
    return compute_diploma_hash(diploma_number, student_pin, university_code).hex()


def compute_data_hash(data: dict) -> str:
    """Compute SHA-256 hash of arbitrary data for integrity checking."""
    import hashlib
    import json

    content = json.dumps(data, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(content.encode()).hexdigest()
