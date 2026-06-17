"""Add stock (IN movement) use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.stock_dto import (
    AddStockInputDTO, AddStockOutputDTO,
    StockItemOutputDTO, StockMovementOutputDTO,
)
from inventory.domain.entities.stock_movement import StockMovement
from inventory.domain.ports.repositories import (
    StockRepository, ProductRepository, StockMovementRepository,
)
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork
from inventory.domain.exceptions.domain_exceptions import NotFoundException
from inventory.domain.exceptions.stock_exceptions import ProductInactiveException


class AddStockUseCase(AbstractUseCase[AddStockInputDTO, AddStockOutputDTO]):
    """Registers a stock entry (IN movement)."""

    def __init__(
        self,
        stock_repo: StockRepository,
        product_repo: ProductRepository,
        movement_repo: StockMovementRepository,
        uow: AbstractUnitOfWork,
    ):
        self.stock_repo = stock_repo
        self.product_repo = product_repo
        self.movement_repo = movement_repo
        self.uow = uow

    def execute(self, input_dto: AddStockInputDTO) -> AddStockOutputDTO:
        output = AddStockOutputDTO()
        try:
            product = self.product_repo.get_by_id(input_dto.product_id)
            if product is None:
                raise NotFoundException("Product", str(input_dto.product_id))
            if not product.is_active:
                raise ProductInactiveException(product.name)

            stock_item = self.stock_repo.get_by_product(input_dto.product_id)
            if stock_item is None:
                from inventory.domain.entities.stock_item import StockItem
                stock_item = StockItem(product_id=product.id)
                stock_item = self.stock_repo.add(stock_item)

            stock_item.add_quantity(input_dto.quantity)

            movement = StockMovement.create_in(
                product_id=input_dto.product_id,
                quantity=input_dto.quantity,
                unit_price=input_dto.unit_price,
                reason=input_dto.reason,
                supplier_id=input_dto.supplier_id,
                user_id=input_dto.user_id,
            )

            self.movement_repo.add(movement)
            updated = self.stock_repo.update(stock_item)
            self.uow.commit()

            output.stock_item = StockItemOutputDTO(
                id=updated.id,
                product_id=updated.product_id,
                product_name=product.name,
                product_sku=str(product.sku),
                quantity=updated.quantity,
                min_stock=updated.threshold.min_stock,
                ideal_stock=updated.threshold.ideal_stock,
                location=updated.location,
                last_movement_at=updated.last_movement_at,
            )
            output.movement = StockMovementOutputDTO(
                id=movement.id,
                product_id=movement.product_id,
                movement_type=movement.movement_type.value,
                quantity=movement.quantity,
                unit_price=movement.unit_price,
                reason=movement.reason,
                supplier_id=movement.supplier_id,
                user_id=movement.user_id,
                created_at=movement.created_at,
            )
        except Exception as e:
            output.add_error(str(e))
        return output
