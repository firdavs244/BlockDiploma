"""Tests for hash_service."""

import pytest

from app.services.hash_service import (
    build_diploma_metadata,
    compute_data_hash,
    compute_diploma_hash,
    generate_diploma_hash,
    hash_to_hex,
    hex_to_hash,
    normalize_diploma_number,
    validate_diploma_number,
)


class TestGenerateDiplomaHash:
    def test_returns_bytes(self):
        result = generate_diploma_hash("AA 1234567", "TUIT")
        assert isinstance(result, bytes)
        assert len(result) == 32

    def test_deterministic(self):
        h1 = generate_diploma_hash("AA 1234567", "TUIT")
        h2 = generate_diploma_hash("AA 1234567", "TUIT")
        assert h1 == h2

    def test_different_inputs(self):
        h1 = generate_diploma_hash("AA 1234567", "TUIT")
        h2 = generate_diploma_hash("BB 7654321", "TUIT")
        assert h1 != h2

    def test_different_university(self):
        h1 = generate_diploma_hash("AA 1234567", "TUIT")
        h2 = generate_diploma_hash("AA 1234567", "SDU")
        assert h1 != h2

    def test_normalizes_case(self):
        h1 = generate_diploma_hash("aa 1234567", "tuit")
        h2 = generate_diploma_hash("AA 1234567", "TUIT")
        assert h1 == h2

    def test_normalizes_whitespace(self):
        h1 = generate_diploma_hash("  AA 1234567  ", "  TUIT  ")
        h2 = generate_diploma_hash("AA 1234567", "TUIT")
        assert h1 == h2


class TestHashConversion:
    def test_hash_to_hex_format(self):
        h = generate_diploma_hash("AA 1234567", "TUIT")
        hex_str = hash_to_hex(h)
        assert hex_str.startswith("0x")
        assert len(hex_str) == 66  # 0x + 64 hex chars

    def test_hex_to_hash_with_prefix(self):
        h = generate_diploma_hash("AA 1234567", "TUIT")
        hex_str = hash_to_hex(h)
        assert hex_to_hash(hex_str) == h

    def test_hex_to_hash_without_prefix(self):
        h = generate_diploma_hash("AA 1234567", "TUIT")
        hex_str = hash_to_hex(h)[2:]  # strip 0x
        assert hex_to_hash(hex_str) == h

    def test_roundtrip(self):
        original = generate_diploma_hash("XX 9999999", "CODE")
        assert hex_to_hash(hash_to_hex(original)) == original


class TestValidateDiplomaNumber:
    def test_valid(self):
        assert validate_diploma_number("AA 1234567") is True
        assert validate_diploma_number("ZZ 0000000") is True

    def test_invalid_lowercase(self):
        assert validate_diploma_number("aa 1234567") is False

    def test_invalid_no_space(self):
        assert validate_diploma_number("AA1234567") is False

    def test_invalid_too_few_digits(self):
        assert validate_diploma_number("AA 123456") is False

    def test_invalid_too_many_digits(self):
        assert validate_diploma_number("AA 12345678") is False

    def test_invalid_letters_in_digits(self):
        assert validate_diploma_number("AA 123456A") is False

    def test_empty_string(self):
        assert validate_diploma_number("") is False


class TestNormalizeDiplomaNumber:
    def test_uppercase(self):
        assert normalize_diploma_number("aa 1234567") == "AA 1234567"

    def test_strip_whitespace(self):
        assert normalize_diploma_number("  AA 1234567  ") == "AA 1234567"


class TestBuildDiplomaMetadata:
    def test_all_fields(self):
        meta = build_diploma_metadata(
            diploma_number="AA 1234567",
            diploma_serial="AB",
            student_full_name="Test Student",
            student_pin="12345678901234",
            degree="BACHELOR",
            education_form="KUNDUZGI",
            speciality="CS",
            faculty="IT",
            graduation_year=2024,
            gpa="4.5",
            university_code="TUIT",
            university_name="TUIT University",
        )
        assert meta["diploma_number"] == "AA 1234567"
        assert meta["graduation_year"] == 2024
        assert meta["university_code"] == "TUIT"
        assert meta["gpa"] == "4.5"

    def test_gpa_none(self):
        meta = build_diploma_metadata(
            diploma_number="BB 1234567",
            diploma_serial="CD",
            student_full_name="Student",
            student_pin="98765432109876",
            degree="MASTER",
            education_form="SIRTQI",
            speciality="Math",
            faculty="Science",
            graduation_year=2023,
            gpa=None,
            university_code="SDU",
            university_name="SDU",
        )
        assert meta["gpa"] is None


class TestLegacyFunctions:
    def test_compute_diploma_hash_returns_bytes(self):
        result = compute_diploma_hash("AA 1234567", "12345678901234", "TUIT")
        assert isinstance(result, bytes)
        assert len(result) == 32

    def test_compute_data_hash(self):
        h1 = compute_data_hash({"a": 1, "b": 2})
        h2 = compute_data_hash({"b": 2, "a": 1})
        assert h1 == h2

    def test_compute_data_hash_different(self):
        h1 = compute_data_hash({"a": 1})
        h2 = compute_data_hash({"a": 2})
        assert h1 != h2
