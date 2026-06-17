"""Create a new product use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.product_dto import CreateProductInputDTO, ProductOutputDTO
from inventory.domain.entities.product import Product
from inventory.domain.value_objects.sku import SKU
from inventory.domain.value_objects.money import Money
from inventory.domain.enums.unit_of_measure import UnitOfMeasure
from inventory.domain.ports.repositories import ProductRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork


class CreateProductUseCase(AbstractUseCase[CreateProductInputDTO, ProductOutputDTO]):
    """Creates a new product in the catalog."""

    def __init__(self, product_repo: ProductRepository, uow: AbstractUnitOfWork):
        self.product_repo = product_repo
        self.uow = uow

    def execute(self, input_dto: CreateProductInputDTO) -> ProductOutputDTO:
        output = ProductOutputDTO()
        try:
            product = Product(
                sku=SKU(input_dto.sku),
                name=input_dto.name,
                description=input_dto.description,
                unit_of_measure=UnitOfMeasure(input_dto.unit_of_measure),
                cost_price=Money(amount=input_dto.cost_price),
                selling_price=Money(amount=input_dto.selling_price),
                category_id=input_dto.category_id,
            )
            saved = self.product_repo.add(product)
            self.uow.commit()

            output.id = saved.id
            output.sku = str(saved.sku)
            output.name = saved.name
            output.description = saved.description
            output.category_id = saved.category_id
            output.unit_of_measure = saved.unit_of_measure.value
            output.cost_price = saved.cost_price.amount
            output.selling_price = saved.selling_price.amount
            output.is_active = saved.is_active
            output.created_at = saved.created_at
            output.updated_at = saved.updated_at
        except Exception as e:
            output.add_error(str(e))
        return output
