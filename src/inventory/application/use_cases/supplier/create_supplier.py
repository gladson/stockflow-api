"""Create a supplier use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.supplier_dto import CreateSupplierInputDTO, SupplierOutputDTO
from inventory.domain.entities.supplier import Supplier
from inventory.domain.value_objects.cnpj import CNPJ
from inventory.domain.value_objects.email import Email
from inventory.domain.value_objects.phone import Phone
from inventory.domain.ports.repositories import SupplierRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork


class CreateSupplierUseCase(AbstractUseCase[CreateSupplierInputDTO, SupplierOutputDTO]):
    """Creates a new supplier."""

    def __init__(self, supplier_repo: SupplierRepository, uow: AbstractUnitOfWork):
        self.supplier_repo = supplier_repo
        self.uow = uow

    def execute(self, input_dto: CreateSupplierInputDTO) -> SupplierOutputDTO:
        output = SupplierOutputDTO()
        try:
            supplier = Supplier(
                name=input_dto.name,
                cnpj=CNPJ(input_dto.cnpj) if input_dto.cnpj else None,
                email=Email(input_dto.email) if input_dto.email else None,
                phone=Phone(input_dto.phone) if input_dto.phone else None,
            )
            saved = self.supplier_repo.add(supplier)
            self.uow.commit()

            output.id = saved.id
            output.name = saved.name
            output.cnpj = str(saved.cnpj) if saved.cnpj else None
            output.email = str(saved.email) if saved.email else None
            output.phone = str(saved.phone) if saved.phone else None
            output.is_active = saved.is_active
        except Exception as e:
            output.add_error(str(e))
        return output
