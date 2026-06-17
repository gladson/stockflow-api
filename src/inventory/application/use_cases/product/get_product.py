"""Get a product by ID use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.product_dto import GetProductInputDTO, ProductOutputDTO
from inventory.domain.ports.repositories import ProductRepository
from inventory.domain.exceptions.domain_exceptions import NotFoundException


class GetProductUseCase(AbstractUseCase[GetProductInputDTO, ProductOutputDTO]):
    """Fetches a single product by ID."""

    def __init__(self, product_repo: ProductRepository):
        self.product_repo = product_repo

    def execute(self, input_dto: GetProductInputDTO) -> ProductOutputDTO:
        output = ProductOutputDTO()
        try:
            product = self.product_repo.get_by_id(input_dto.id)
            if product is None:
                raise NotFoundException("Product", str(input_dto.id))
            output.id = product.id
            output.sku = str(product.sku)
            output.name = product.name
            output.description = product.description
            output.category_id = product.category_id
            output.unit_of_measure = product.unit_of_measure.value
            output.cost_price = product.cost_price.amount
            output.selling_price = product.selling_price.amount
            output.is_active = product.is_active
            output.created_at = product.created_at
            output.updated_at = product.updated_at
        except Exception as e:
            output.add_error(str(e))
        return output
