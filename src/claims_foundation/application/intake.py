"""Atomic application use cases for the database foundation."""

from collections.abc import Callable

from claims_foundation.application.ports import TransactionManager
from claims_foundation.domain.claims import ClaimDraft, InitialDocument, IntakeIdentifiers


class CreateInitialIntake:
    """Create a claim, logical document, and first pending version atomically."""

    def __init__(self, transaction_factory: Callable[[], TransactionManager]) -> None:
        self._transaction_factory = transaction_factory

    async def execute(self, claim: ClaimDraft, document: InitialDocument) -> IntakeIdentifiers:
        async with self._transaction_factory() as repository:
            return await repository.create_initial_intake(claim, document)
