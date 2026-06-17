"""List suppliers with pagination."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.supplier_dto import SupplierOutputDTO
from inventory.application.dto.pagination_dto import PaginationParams, PaginatedOutput
from inventory.domain.ports.repositories import SupplierRepository


class ListSuppliersUseCase(AbstractUseCase[dict, PaginatedOutput[SupplierOutputDTO]]):
    """Lists suppliers with pagination."""

    def __init__(self, supplier_repo: SupplierRepository):
        self.supplier_repo = supplier_repo

    def execute(self, input_dto: dict | None = None) -> PaginatedOutput[SupplierOutputDTO]:
        try:
            data = input_dto or {}
            page = data.get("page", 1)
            limit = data.get("limit", 20)
            active_only = data.get("active_only", True)
            params = PaginationParams(page=page, limit=limit)

            total = self.supplier_repo.count_all(active_only=active_only)
            suppliers = self.supplier_repo.list_all(active_only=active_only)
            paged = suppliers[params.offset : params.offset + params.limit]

            docs = [
                SupplierOutputDTO(
                    id=s.id, name=s.name,
                    cnpj=str(s.cnpj) if s.cnpj else None,
                    email=str(s.email) if s.email else None,
                    phone=str(s.phone) if s.phone else None,
                    is_active=s.is_active,
                    supplied_product_ids=s.supplied_product_ids,
                )
                for s in paged
            ]
            return PaginatedOutput.from_results(docs=docs, total=total, params=params)
        except Exception as e:
            output = PaginatedOutput[SupplierOutputDTO]()
            output.add_error(str(e))
            return output
