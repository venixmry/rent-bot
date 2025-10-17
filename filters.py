from pydantic import BaseModel, Field

class SearchFilters(BaseModel):
    city: str | None = None
    address_contains: str | None = None
    price_min: int | None = None
    price_max: int | None = None
    rooms_min: float | None = None
    rooms_max: float | None = None
    brokerage: str = Field("any", pattern="^(with|without|any)$")
