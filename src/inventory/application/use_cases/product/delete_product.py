"""Delete (deactivate) a product use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.product_dto import GetProductInputDTO, ProductOutputDTO
from inventory.domain.ports.repositories import ProductRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork


class DeleteProductUseCase(AbstractUseCase[GetProductInputDTO, ProductOutputDTO]):
    """Soft-deletes a product by deactivating it."""

    def __init__(self, product_repo: ProductRepository, uow: AbstractUnitOfWork):
        self.product_repo = product_repo
        self.uow = uow

    def execute(self, input_dto: GetProductInputDTO) -> ProductOutputDTO:
        output = ProductOutputDTO()
        try:
            self.product_repo.delete(input_dto.id)
            self.uow.commit()
            output.id = input_dto.id
        except Exception as e:
            output.add_error(str(e))
        return output
