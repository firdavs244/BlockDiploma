"""Diploma service orchestrating database, blockchain, and IPFS operations."""

import asyncio
import json
import logging
import uuid
from datetime import datetime, timezone

from app.core.exceptions import (
    AlreadyExistsException,
    BlockchainException,
    NotFoundException,
    ValidationException,
)
from app.models.diploma import Diploma, DiplomaStatus
from app.repositories.audit_log_repo import AuditLogRepository
from app.repositories.diploma_repo import DiplomaRepository
from app.repositories.university_repo import UniversityRepository
from app.repositories.verification_log_repo import VerificationLogRepository
from app.schemas.diploma import DiplomaCreate, DiplomaUpdate
from app.services.blockchain.diploma_ops import DiplomaBlockchainOps
from app.services.hash_service import (
    build_diploma_metadata,
    generate_diploma_hash,
    hash_to_hex,
    hex_to_hash,
    validate_diploma_number,
)
from app.services.ipfs.base import BaseIPFSClient
from app.services.telegram_service import TelegramService

logger = logging.getLogger(__name__)


class DiplomaService:
    """Service layer for diploma lifecycle management.

    Coordinates between database (repositories), blockchain, and IPFS.
    """

    def __init__(
        self,
        diploma_repo: DiplomaRepository,
        university_repo: UniversityRepository,
        audit_repo: AuditLogRepository,
        verification_repo: VerificationLogRepository,
        blockchain_diploma_ops: DiplomaBlockchainOps,
        ipfs_client: BaseIPFSClient,
        telegram_service: TelegramService | None = None,
    ) -> None:
        self._diploma_repo = diploma_repo
        self._university_repo = university_repo
        self._audit_repo = audit_repo
        self._verification_repo = verification_repo
        self._blockchain = blockchain_diploma_ops
        self._ipfs = ipfs_client
        self._telegram = telegram_service

    async def issue_diploma(
        self, data: DiplomaCreate, issued_by_user_id: uuid.UUID
    ) -> Diploma:
        """Issue a new diploma: validate, IPFS upload, blockchain, DB save."""
        if not validate_diploma_number(data.diploma_number):
            raise ValidationException(
                code="INVALID_DIPLOMA_NUMBER",
                message="Diploma number must match format: XX 0000000",
            )

        university = await self._university_repo.get_by_id(data.university_id)
        if not university:
            raise NotFoundException(
                code="UNIVERSITY_NOT_FOUND",
                message=f"University {data.university_id} not found",
            )
        if not university.is_active:
            raise ValidationException(
                code="UNIVERSITY_INACTIVE",
                message="University is not active",
            )

        existing = await self._diploma_repo.get_by_number_and_university(
            data.diploma_number, data.university_id
        )
        if existing:
            raise AlreadyExistsException(
                code="DIPLOMA_EXISTS",
                message=f"Diploma {data.diploma_number} already exists",
            )

        diploma_hash = generate_diploma_hash(
            data.diploma_number, university.code
        )
        diploma_hash_hex = hash_to_hex(diploma_hash)

        speciality = data.speciality or data.specialization_name or ""
        faculty = data.faculty or ""

        metadata = build_diploma_metadata(
            diploma_number=data.diploma_number,
            diploma_serial=data.diploma_serial or "",
            student_full_name=data.student_full_name,
            student_pin=data.student_pin or "",
            degree=data.degree,
            education_form=data.education_form,
            speciality=speciality,
            faculty=faculty,
            graduation_year=data.graduation_year,
            gpa=data.gpa,
            university_code=university.code,
            university_name=university.name,
        )

        ipfs_result = await self._ipfs.upload_json(
            metadata, name=f"diploma_{data.diploma_number}"
        )

        tx_hash = None
        status = DiplomaStatus.PENDING
        try:
            if university.wallet_address and self._blockchain._client.is_available:
                private_key = self._get_university_private_key(university)
                result = await asyncio.to_thread(
                    self._blockchain.issue,
                    diploma_hash,
                    ipfs_result.cid,
                    university.wallet_address,
                    private_key,
                )
                tx_hash = result["tx_hash"]
                status = DiplomaStatus.ACTIVE
        except (BlockchainException, Exception) as exc:
            logger.warning(
                "Blockchain registration failed for diploma %s: %s",
                data.diploma_number,
                exc,
            )

        diploma = await self._diploma_repo.create(
            diploma_number=data.diploma_number,
            diploma_serial=data.diploma_serial,
            student_full_name=data.student_full_name,
            student_full_name_en=data.student_full_name_en,
            student_pin=data.student_pin,
            degree=data.degree,
            education_form=data.education_form,
            speciality=speciality,
            specialization_name=data.specialization_name,
            faculty=faculty,
            graduation_year=data.graduation_year,
            gpa=data.gpa,
            university_id=data.university_id,
            registered_by_id=issued_by_user_id,
            status=status,
            blockchain_tx_hash=tx_hash,
            blockchain_diploma_hash=diploma_hash_hex,
            ipfs_hash=ipfs_result.cid,
        )

        await self._audit_repo.create_log(
            user_id=issued_by_user_id,
            action="DIPLOMA_ISSUED",
            entity_type="diploma",
            entity_id=str(diploma.id),
            details=json.dumps({"diploma_number": data.diploma_number}),
        )

        if self._telegram:
            try:
                await self._telegram.notify_diploma_issued(
                    data.diploma_number, data.student_full_name, university.name
                )
            except Exception:
                logger.exception("Telegram notification failed for diploma issue")

        return diploma

    async def verify_diploma(
        self,
        diploma_number: str,
        university_code: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> dict:
        """Verify a diploma by number and university code."""
        diploma_hash = generate_diploma_hash(diploma_number, university_code)
        return await self._verify_common(
            diploma_hash, diploma_number, ip_address, user_agent
        )

    async def verify_by_hash(
        self,
        diploma_hash_hex: str,
        ip_address: str | None = None,
        user_agent: str | None = None,
    ) -> dict:
        """Verify a diploma by its raw hash."""
        diploma_hash = hex_to_hash(diploma_hash_hex)
        return await self._verify_common(
            diploma_hash, diploma_hash_hex, ip_address, user_agent
        )

    async def _verify_common(
        self,
        diploma_hash: bytes,
        identifier: str,
        ip_address: str | None,
        user_agent: str | None,
    ) -> dict:
        """Shared verification logic for both verify methods."""
        blockchain_data = None
        try:
            blockchain_data = await asyncio.to_thread(
                self._blockchain.verify, diploma_hash
            )
        except BlockchainException:
            logger.warning("Blockchain verification failed, falling back to DB")

        diploma_hash_hex = hash_to_hex(diploma_hash)
        db_diploma = await self._diploma_repo.get_by_blockchain_hash(
            diploma_hash_hex
        )

        found = False
        is_revoked = False
        version = 0

        if blockchain_data and blockchain_data["exists"]:
            found = True
            is_revoked = blockchain_data["is_revoked"]
            version = blockchain_data["version"]
        elif db_diploma:
            found = True
            is_revoked = db_diploma.status == DiplomaStatus.REVOKED

        result_status = "NOT_FOUND"
        if found and is_revoked:
            result_status = "REVOKED"
        elif found:
            result_status = "FOUND"

        await self._verification_repo.create_log(
            diploma_number=identifier,
            verification_method="BLOCKCHAIN" if blockchain_data else "DATABASE",
            result=result_status,
            ip_address=ip_address,
            user_agent=user_agent,
        )

        result: dict = {
            "found": found,
            "is_revoked": is_revoked,
            "version": version,
            "diploma": db_diploma,
            "verified_at": datetime.now(timezone.utc),
        }

        if blockchain_data and blockchain_data["exists"]:
            result["blockchain"] = {
                "tx_hash": diploma_hash_hex,
                "issued_at": datetime.fromtimestamp(
                    blockchain_data["issued_at"], tz=timezone.utc
                ),
                "ipfs_hash": blockchain_data["ipfs_hash"],
            }

        return result

    async def revoke_diploma(
        self,
        diploma_id: uuid.UUID,
        reason: str,
        revoked_by_user_id: uuid.UUID,
    ) -> Diploma:
        """Revoke a diploma on blockchain and in database."""
        diploma = await self._diploma_repo.get_by_id(diploma_id)
        if not diploma:
            raise NotFoundException(
                code="DIPLOMA_NOT_FOUND",
                message=f"Diploma {diploma_id} not found",
            )
        if diploma.status == DiplomaStatus.REVOKED:
            raise ValidationException(
                code="ALREADY_REVOKED",
                message="Diploma is already revoked",
            )

        if diploma.blockchain_diploma_hash and diploma.university:
            try:
                university = diploma.university
                if university.wallet_address and self._blockchain._client.is_available:
                    private_key = self._get_university_private_key(university)
                    diploma_hash = hex_to_hash(diploma.blockchain_diploma_hash)
                    await asyncio.to_thread(
                        self._blockchain.revoke,
                        diploma_hash,
                        reason,
                        university.wallet_address,
                        private_key,
                    )
            except (BlockchainException, Exception) as exc:
                logger.warning(
                    "Blockchain revocation failed for %s: %s",
                    diploma_id,
                    exc,
                )

        await self._diploma_repo.update(
            diploma_id,
            status=DiplomaStatus.REVOKED,
            revocation_reason=reason,
        )

        await self._audit_repo.create_log(
            user_id=revoked_by_user_id,
            action="DIPLOMA_REVOKED",
            entity_type="diploma",
            entity_id=str(diploma_id),
            details=json.dumps({"reason": reason}),
        )

        if self._telegram:
            try:
                await self._telegram.notify_diploma_revoked(
                    diploma.diploma_number, diploma.student_full_name, reason
                )
            except Exception:
                logger.exception("Telegram notification failed for diploma revoke")

        return await self._diploma_repo.get_by_id(diploma_id)  # type: ignore

    async def update_diploma(
        self,
        diploma_id: uuid.UUID,
        update_data: DiplomaUpdate,
        updated_by_user_id: uuid.UUID,
    ) -> Diploma:
        """Update diploma data, sync to IPFS/blockchain, create version."""
        diploma = await self._diploma_repo.get_by_id(diploma_id)
        if not diploma:
            raise NotFoundException(
                code="DIPLOMA_NOT_FOUND",
                message=f"Diploma {diploma_id} not found",
            )
        if diploma.status == DiplomaStatus.REVOKED:
            raise ValidationException(
                code="DIPLOMA_REVOKED",
                message="Cannot update a revoked diploma",
            )

        changes = update_data.model_dump(exclude_unset=True)
        if not changes:
            return diploma

        updated = await self._diploma_repo.update(diploma_id, **changes)

        await self._audit_repo.create_log(
            user_id=updated_by_user_id,
            action="DIPLOMA_UPDATED",
            entity_type="diploma",
            entity_id=str(diploma_id),
            details=json.dumps({"fields": list(changes.keys())}),
        )

        return updated  # type: ignore

    async def get_diploma(self, diploma_id: uuid.UUID) -> Diploma | None:
        """Simple database lookup by ID."""
        return await self._diploma_repo.get_by_id(diploma_id)

    async def list_diplomas(
        self,
        university_id: uuid.UUID | None = None,
        status: str | None = None,
        degree: str | None = None,
        graduation_year: int | None = None,
        faculty: str | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> tuple[list[Diploma], int]:
        """Paginated list with optional filters. Returns (items, total)."""
        if university_id:
            items = await self._diploma_repo.get_by_university(
                university_id,
                skip=skip,
                limit=limit,
                degree=degree,
                graduation_year=graduation_year,
                faculty=faculty,
                status=status,
            )
            total = await self._diploma_repo.count_by_university(university_id)
        elif status:
            items = await self._diploma_repo.get_by_status(
                status, skip=skip, limit=limit
            )
            total = await self._diploma_repo.count()
        else:
            items = await self._diploma_repo.get_all(skip=skip, limit=limit)
            total = await self._diploma_repo.count()
        return items, total

    async def get_diploma_history(self, diploma_id: uuid.UUID) -> list:
        """Get all versions of a diploma."""
        diploma = await self._diploma_repo.get_by_id(diploma_id)
        if not diploma:
            raise NotFoundException(
                code="DIPLOMA_NOT_FOUND",
                message=f"Diploma {diploma_id} not found",
            )
        return diploma.versions if hasattr(diploma, "versions") else []

    def _get_university_private_key(self, university) -> str:
        """Look up university private key from deployment data."""
        try:
            client = self._blockchain._client
            for role, account in client.deployment.get("accounts", {}).items():
                if (
                    account.get("address", "").lower()
                    == (university.wallet_address or "").lower()
                ):
                    return account["privateKey"]
        except Exception:
            pass
        raise ValueError(
            f"No private key found for university wallet: "
            f"{university.wallet_address}"
        )
