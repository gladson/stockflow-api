"""Update an existing product use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.product_dto import UpdateProductInputDTO, ProductOutputDTO
from inventory.domain.ports.repositories import ProductRepository
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork
from inventory.domain.exceptions.domain_exceptions import NotFoundException
from inventory.domain.value_objects.money import Money
from inventory.domain.enums.unit_of_measure import UnitOfMeasure


class UpdateProductUseCase(AbstractUseCase[UpdateProductInputDTO, ProductOutputDTO]):
    """Updates fields of an existing product."""

    def __init__(self, product_repo: ProductRepository, uow: AbstractUnitOfWork):
        self.product_repo = product_repo
        self.uow = uow

    def execute(self, input_dto: UpdateProductInputDTO) -> ProductOutputDTO:
        output = ProductOutputDTO()
        try:
            product = self.product_repo.get_by_id(input_dto.id)
            if product is None:
                raise NotFoundException("Product", str(input_dto.id))

            if input_dto.name is not None:
                product.name = input_dto.name
            if input_dto.description is not None:
                product.description = input_dto.description
            if input_dto.category_id is not None:
                product.category_id = input_dto.category_id
            if input_dto.unit_of_measure is not None:
                product.unit_of_measure = UnitOfMeasure(input_dto.unit_of_measure)
            if input_dto.cost_price is not None or input_dto.selling_price is not None:
                cost = Money(amount=input_dto.cost_price) if input_dto.cost_price is not None else product.cost_price
                selling = Money(amount=input_dto.selling_price) if input_dto.selling_price is not None else product.selling_price
                product.update_prices(cost, selling)
            if input_dto.is_active is not None:
                if input_dto.is_active:
                    product.activate()
                else:
                    product.deactivate()

            updated = self.product_repo.update(product)
            self.uow.commit()

            output.id = updated.id
            output.sku = str(updated.sku)
            output.name = updated.name
            output.description = updated.description
            output.category_id = updated.category_id
            output.unit_of_measure = updated.unit_of_measure.value
            output.cost_price = updated.cost_price.amount
            output.selling_price = updated.selling_price.amount
            output.is_active = updated.is_active
            output.created_at = updated.created_at
            output.updated_at = updated.updated_at
        except Exception as e:
            output.add_error(str(e))
        return output
