"""Link/unlink a product to a supplier use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.supplier_dto import LinkSupplierProductInputDTO, SupplierOutputDTO
from inventory.domain.ports.repositories import SupplierRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork
from inventory.domain.exceptions.domain_exceptions import NotFoundException


class LinkSupplierProductUseCase(AbstractUseCase[LinkSupplierProductInputDTO, SupplierOutputDTO]):
    """Links a product to a supplier."""

    def __init__(self, supplier_repo: SupplierRepository, uow: AbstractUnitOfWork):
        self.supplier_repo = supplier_repo
        self.uow = uow

    def execute(self, input_dto: LinkSupplierProductInputDTO) -> SupplierOutputDTO:
        output = SupplierOutputDTO()
        try:
            supplier = self.supplier_repo.get_by_id(input_dto.supplier_id)
            if supplier is None:
                raise NotFoundException("Supplier", str(input_dto.supplier_id))

            supplier.link_product(input_dto.product_id)
            updated = self.supplier_repo.update(supplier)
            self.uow.commit()

            output.id = updated.id
            output.name = updated.name
            output.cnpj = str(updated.cnpj) if updated.cnpj else None
            output.email = str(updated.email) if updated.email else None
            output.phone = str(updated.phone) if updated.phone else None
            output.is_active = updated.is_active
            output.supplied_product_ids = updated.supplied_product_ids
        except Exception as e:
            output.add_error(str(e))
        return output
