"""Pagination DTOs — mongoose-paginate compatible envelope."""

import math
from dataclasses import dataclass, field
from typing import Generic, TypeVar

from inventory.application.dto.base_dto import BaseOutputDTO

T = TypeVar("T")


@dataclass
class PaginationParams:
    """Input pagination parameters (page-based)."""
    page: int = 1
    limit: int = 20

    def __post_init__(self):
        if self.page < 1:
            self.page = 1
        if self.limit < 1:
            self.limit = 20
        if self.limit > 100:
            self.limit = 100

    @property
    def offset(self) -> int:
        """Calculated offset for SQL queries."""
        return (self.page - 1) * self.limit


@dataclass
class PaginatedOutput(BaseOutputDTO, Generic[T]):
    """mongoose-paginate compatible output envelope.

    Usage:
        output = PaginatedOutput.from_results(
            docs=products, total=500, params=PaginationParams(page=1, limit=20)
        )
    """

    docs: list[T] = field(default_factory=list)
    totalDocs: int = 0
    limit: int = 20
    totalPages: int = 0
    page: int = 1
    pagingCounter: int = 0
    hasPrevPage: bool = False
    hasNextPage: bool = False
    prevPage: int | None = None
    nextPage: int | None = None

    @classmethod
    def from_results(
        cls,
        docs: list[T],
        total: int,
        params: PaginationParams,
    ) -> "PaginatedOutput[T]":
        """Build a paginated output from query results and total count."""
        total_pages = math.ceil(total / params.limit) if total > 0 else 1
        page = params.page
        limit = params.limit

        return cls(
            docs=docs,
            totalDocs=total,
            limit=limit,
            totalPages=total_pages,
            page=page,
            pagingCounter=(page - 1) * limit + 1 if docs else 0,
            hasPrevPage=page > 1,
            hasNextPage=page < total_pages,
            prevPage=page - 1 if page > 1 else None,
            nextPage=page + 1 if page < total_pages else None,
        )
