class DomainError(Exception):
    """Erreur métier de base."""


class InvalidQuantity(DomainError):
    pass


class InsufficientStock(DomainError):
    pass


class ProductNotFound(DomainError):
    pass


class ProductAlreadyExists(DomainError):
    pass
