"""Remove stock (OUT movement) use case."""

from inventory.application.use_cases.base_use_case import AbstractUseCase
from inventory.application.dto.stock_dto import (
    RemoveStockInputDTO, RemoveStockOutputDTO,
    StockItemOutputDTO, StockMovementOutputDTO,
)
from inventory.domain.entities.stock_movement import StockMovement
from inventory.domain.ports.repositories import (
    StockRepository, ProductRepository, StockMovementRepository,
)
from inventory.domain.ports.unit_of_work import AbstractUnitOfWork
from inventory.domain.exceptions.domain_exceptions import NotFoundException
from inventory.domain.exceptions.stock_exceptions import (
    ProductInactiveException, InsufficientStockException,
)


class RemoveStockUseCase(AbstractUseCase[RemoveStockInputDTO, RemoveStockOutputDTO]):
    """Registers a stock exit (OUT movement)."""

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

    def execute(self, input_dto: RemoveStockInputDTO) -> RemoveStockOutputDTO:
        output = RemoveStockOutputDTO()
        try:
            product = self.product_repo.get_by_id(input_dto.product_id)
            if product is None:
                raise NotFoundException("Product", str(input_dto.product_id))
            if not product.is_active:
                raise ProductInactiveException(product.name)

            stock_item = self.stock_repo.get_by_product(input_dto.product_id)
            if stock_item is None:
                raise InsufficientStockException(product.name, input_dto.quantity, 0)

            stock_item.remove_quantity(input_dto.quantity)

            movement = StockMovement.create_out(
                product_id=input_dto.product_id,
                quantity=input_dto.quantity,
                reason=input_dto.reason,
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
                created_at=movement.created_at,
            )
        except Exception as e:
            output.add_error(str(e))
        return output
