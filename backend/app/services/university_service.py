"""University service for managing university records."""

import asyncio
import json
import logging
import uuid

from app.core.exceptions import (
    AlreadyExistsException,
    BlockchainException,
    NotFoundException,
    ValidationException,
)
from app.models.university import University
from app.repositories.audit_log_repo import AuditLogRepository
from app.repositories.university_repo import UniversityRepository
from app.schemas.university import UniversityCreate, UniversityUpdate
from app.services.blockchain.university_ops import UniversityBlockchainOps
from app.services.telegram_service import TelegramService

logger = logging.getLogger(__name__)


class UniversityService:
    """Service for university CRUD and blockchain registration."""

    def __init__(
        self,
        university_repo: UniversityRepository,
        audit_repo: AuditLogRepository,
        blockchain_university_ops: UniversityBlockchainOps,
        telegram_service: TelegramService | None = None,
    ) -> None:
        self._university_repo = university_repo
        self._audit_repo = audit_repo
        self._blockchain = blockchain_university_ops
        self._telegram = telegram_service

    async def register_university(
        self,
        data: UniversityCreate,
        registered_by_user_id: uuid.UUID,
        wallet_address: str | None = None,
    ) -> University:
        """Register a new university in DB and optionally on blockchain."""
        existing = await self._university_repo.get_by_code(data.code)
        if existing:
            raise AlreadyExistsException(
                code="UNIVERSITY_CODE_EXISTS",
                message=f"University with code {data.code} already exists",
            )

        if wallet_address:
            existing_wallet = await self._university_repo.get_by_wallet_address(
                wallet_address
            )
            if existing_wallet:
                raise AlreadyExistsException(
                    code="WALLET_ALREADY_USED",
                    message="Wallet address already associated with another university",
                )

        # Register on blockchain if wallet provided
        if wallet_address:
            try:
                ministry_addr, ministry_key = (
                    self._blockchain._client.get_account_key("ministry")
                )
                await asyncio.to_thread(
                    self._blockchain.register,
                    wallet_address,
                    data.name,
                    ministry_addr,
                    ministry_key,
                )
            except (BlockchainException, Exception) as exc:
                logger.warning("Blockchain registration failed: %s", exc)

        university = await self._university_repo.create(
            name=data.name,
            code=data.code,
            address=data.address,
            phone=data.phone,
            email=data.email,
            website=data.website,
            logo_url=data.logo_url,
            wallet_address=wallet_address,
            is_active=True,
        )

        await self._audit_repo.create_log(
            user_id=registered_by_user_id,
            action="UNIVERSITY_REGISTERED",
            entity_type="university",
            entity_id=str(university.id),
            details=json.dumps({"code": data.code, "name": data.name}),
        )

        if self._telegram:
            try:
                await self._telegram.notify_university_registered(data.name, data.code)
            except Exception:
                logger.exception("Telegram notification failed for university register")

        return university

    async def deactivate_university(
        self,
        university_id: uuid.UUID,
        deactivated_by_user_id: uuid.UUID,
    ) -> University:
        """Deactivate a university in DB and on blockchain."""
        university = await self._university_repo.get_by_id(university_id)
        if not university:
            raise NotFoundException(
                code="UNIVERSITY_NOT_FOUND",
                message=f"University {university_id} not found",
            )
        if not university.is_active:
            raise ValidationException(
                code="ALREADY_INACTIVE",
                message="University is already inactive",
            )

        if university.wallet_address:
            try:
                ministry_addr, ministry_key = (
                    self._blockchain._client.get_account_key("ministry")
                )
                await asyncio.to_thread(
                    self._blockchain.deactivate,
                    university.wallet_address,
                    ministry_addr,
                    ministry_key,
                )
            except (BlockchainException, Exception) as exc:
                logger.warning(
                    "Blockchain deactivation failed for %s: %s",
                    university_id,
                    exc,
                )

        await self._university_repo.update(university_id, is_active=False)

        await self._audit_repo.create_log(
            user_id=deactivated_by_user_id,
            action="UNIVERSITY_DEACTIVATED",
            entity_type="university",
            entity_id=str(university_id),
        )

        return await self._university_repo.get_by_id(university_id)  # type: ignore

    async def reactivate_university(
        self,
        university_id: uuid.UUID,
        reactivated_by_user_id: uuid.UUID,
    ) -> University:
        """Reactivate a university in DB and on blockchain."""
        university = await self._university_repo.get_by_id(university_id)
        if not university:
            raise NotFoundException(
                code="UNIVERSITY_NOT_FOUND",
                message=f"University {university_id} not found",
            )
        if university.is_active:
            raise ValidationException(
                code="ALREADY_ACTIVE",
                message="University is already active",
            )

        if university.wallet_address:
            try:
                ministry_addr, ministry_key = (
                    self._blockchain._client.get_account_key("ministry")
                )
                await asyncio.to_thread(
                    self._blockchain.reactivate,
                    university.wallet_address,
                    ministry_addr,
                    ministry_key,
                )
            except (BlockchainException, Exception) as exc:
                logger.warning(
                    "Blockchain reactivation failed for %s: %s",
                    university_id,
                    exc,
                )

        await self._university_repo.update(university_id, is_active=True)

        await self._audit_repo.create_log(
            user_id=reactivated_by_user_id,
            action="UNIVERSITY_REACTIVATED",
            entity_type="university",
            entity_id=str(university_id),
        )

        return await self._university_repo.get_by_id(university_id)  # type: ignore

    async def get_university(self, university_id: uuid.UUID) -> University | None:
        """Simple database lookup."""
        return await self._university_repo.get_by_id(university_id)

    async def get_university_by_code(self, code: str) -> University | None:
        """Database lookup by code."""
        return await self._university_repo.get_by_code(code)

    async def list_universities(
        self,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = False,
    ) -> tuple[list[University], int]:
        """Paginated list, optionally filtered to active only."""
        if active_only:
            items = await self._university_repo.get_active(
                skip=skip, limit=limit
            )
        else:
            items = await self._university_repo.get_all(
                skip=skip, limit=limit
            )
        total = await self._university_repo.count()
        return items, total

    async def get_blockchain_stats(self, university_id: uuid.UUID) -> dict:
        """Get university stats from DB + blockchain."""
        university = await self._university_repo.get_by_id(university_id)
        if not university:
            raise NotFoundException(
                code="UNIVERSITY_NOT_FOUND",
                message=f"University {university_id} not found",
            )

        stats: dict = {"university_id": str(university_id), "name": university.name}

        if university.wallet_address:
            try:
                info = await asyncio.to_thread(
                    self._blockchain.get_info, university.wallet_address
                )
                stats["blockchain_diploma_count"] = info["diploma_count"]
                stats["blockchain_active"] = info["is_active"]
            except (BlockchainException, Exception):
                stats["blockchain_error"] = "Could not fetch blockchain data"

        return stats
