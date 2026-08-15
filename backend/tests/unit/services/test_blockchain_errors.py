"""Tests for blockchain error mapping."""

import pytest

from app.core.exceptions import (
    AlreadyExistsException,
    AuthorizationException,
    BlockchainException,
    NotFoundException,
    ValidationException,
)
from app.services.blockchain.errors import parse_contract_error


class TestParseContractError:
    def test_diploma_already_exists(self):
        exc = parse_contract_error(Exception("DiplomaAlreadyExists()"))
        assert isinstance(exc, AlreadyExistsException)
        assert exc.code == "DiplomaAlreadyExists"

    def test_diploma_not_found(self):
        exc = parse_contract_error(Exception("DiplomaNotFound()"))
        assert isinstance(exc, NotFoundException)

    def test_diploma_already_revoked(self):
        exc = parse_contract_error(Exception("DiplomaAlreadyRevoked()"))
        assert isinstance(exc, ValidationException)

    def test_university_already_registered(self):
        exc = parse_contract_error(Exception("UniversityAlreadyRegistered()"))
        assert isinstance(exc, AlreadyExistsException)

    def test_university_not_registered(self):
        exc = parse_contract_error(Exception("UniversityNotRegistered()"))
        assert isinstance(exc, NotFoundException)

    def test_university_not_active(self):
        exc = parse_contract_error(Exception("UniversityNotActive()"))
        assert isinstance(exc, ValidationException)

    def test_not_diploma_issuer(self):
        exc = parse_contract_error(Exception("NotDiplomaIssuer()"))
        assert isinstance(exc, AuthorizationException)

    def test_unknown_error(self):
        exc = parse_contract_error(Exception("Something went wrong"))
        assert isinstance(exc, BlockchainException)
        assert exc.code == "CONTRACT_ERROR"
