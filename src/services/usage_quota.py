"""Daily usage quota for paid LLM providers: per visitor and for the whole site.

The deployed app spends the operator's own provider keys (there is no
per-user key field), so each provider can be capped at N analyses per
visitor per UTC day, and all visitors together at one total (ADR-140).
One analysis = one Analyze click, however many model calls the pipeline
makes inside it.

Visitors are never stored in clear: the bucket key is an HMAC of the visitor
id (the client IP on Cloud Run) under a server-side secret, so the stored
documents cannot be reversed into IP addresses by brute force without it.
"""

from __future__ import annotations

import hashlib
import hmac
import ipaddress
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from datetime import datetime, timezone

from src.domain.exceptions import UsageLimitExceededError
from src.domain.interfaces import UsageQuotaStore


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def visitor_network(visitor: str) -> str:
    """The address one visitor is counted under: an IPv6 host controls its whole /64, so that is one visitor."""
    try:
        address = ipaddress.ip_address(visitor)
    except ValueError:
        return visitor
    if isinstance(address, ipaddress.IPv6Address):
        if address.ipv4_mapped is not None:
            return str(address.ipv4_mapped)
        return str(ipaddress.ip_network((address, 64), strict=False))
    return visitor


@dataclass(frozen=True)
class QuotaClaim:
    """One daily counter an analysis must fit in, and what to say when it does not."""

    bucket: str
    limit: int
    refusal: str


class UsageQuotaService:
    """Enforces ``limits`` (provider -> analyses per visitor per UTC day) and
    ``total_limit`` (all visitors and providers) against an atomic
    :class:`UsageQuotaStore`; 0 or absent = unlimited."""

    def __init__(
        self,
        store: UsageQuotaStore | None,
        limits: Mapping[str, int],
        *,
        secret: str,
        total_limit: int = 0,
        clock: Callable[[], datetime] = _utc_now,
    ) -> None:
        self._store = store
        self._limits = {name.lower(): max(0, value) for name, value in limits.items()}
        self._total_limit = max(0, total_limit)
        self._secret = secret.encode("utf-8")
        self._clock = clock

    def limit(self, provider: str) -> int:
        """Daily analyses allowed per visitor for ``provider``; 0 = unlimited."""
        return self._limits.get(provider.lower(), 0) if self._store is not None else 0

    def remaining(self, provider: str, visitor: str) -> int | None:
        """Analyses ``visitor`` has left today with ``provider`` (``None`` = unlimited), never more than the site has.

        Raises:
            UsageQuotaError: The store could not be read.
        """
        store = self._store
        if store is None or not self.limit(provider):
            return None
        return max(0, min(claim.limit - store.claimed(claim.bucket, claim.limit) for claim in self.claims(provider, visitor)))

    def consume(self, provider: str, visitor: str) -> int | None:
        """Spend one analysis of ``visitor``'s daily quota for ``provider``.

        Returns:
            The analyses left after this one (``None`` = unlimited).

        Raises:
            UsageLimitExceededError: The visitor's or the site's daily quota is already used up.
            UsageQuotaError: The store could not be updated.
        """
        left: int | None = None
        if self._store is not None:
            for claim in self.claims(provider, visitor):
                slot = self._store.claim(claim.bucket, claim.limit)
                if slot is None:
                    raise UsageLimitExceededError(claim.refusal)
                if left is None and self.limit(provider):
                    left = claim.limit - slot
        return left

    def claims(self, provider: str, visitor: str) -> list[QuotaClaim]:
        """The counters one analysis spends, also used by the store that reserves them with its job.

        The visitor's comes first: a visitor over their own limit must not use up the site's."""
        found: list[QuotaClaim] = []
        if limit := self.limit(provider):
            found.append(QuotaClaim(self._bucket(provider, visitor), limit,
                                    f"Daily limit reached: {limit} {provider} analyses per visitor per day "
                                    "(resets at 00:00 UTC)."))
        if self._store is not None and self._total_limit:
            found.append(QuotaClaim(f"{self._day()}_total", self._total_limit,
                                    "ProfessorVGC has used all of its analyses for today. "
                                    "Please come back after 00:00 UTC."))
        return found

    def _day(self) -> str:
        return self._clock().astimezone(timezone.utc).strftime("%Y-%m-%d")

    def _bucket(self, provider: str, visitor: str) -> str:
        digest = hmac.new(self._secret, visitor_network(visitor).encode("utf-8"), hashlib.sha256).hexdigest()
        return f"{self._day()}_{provider.lower()}_{digest[:32]}"
