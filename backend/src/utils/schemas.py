from typing import Any, Dict, Optional

from pydantic import BaseModel
from pydantic.alias_generators import to_camel
from pydantic.config import ConfigDict


class BaseConfig(BaseModel):
    model_config = ConfigDict(
        alias_generator=to_camel, populate_by_name=True, from_attributes=True, use_enum_values=True
    )


class CustomPagination(BaseConfig):
    page_number: Optional[int] = None
    page_size: Optional[int] = None
    total_record_count: Optional[int] = None
    pagination: Dict[str, Any] = {}

    def __init__(self, instances: Any, prefix: str, count: int, page: int, page_size: int, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.page_number = page
        self.page_size = page_size
        self.total_record_count = count
        self.records = instances

        if page * page_size >= count:
            self.pagination["next"] = None
        else:
            self.pagination["next"] = f"{prefix}?page={page + 1}&pageSize={page_size}"
        if page > 1:
            self.pagination["previous"] = f"{prefix}?page={page - 1}&pageSize={page_size}"
        else:
            self.pagination["previous"] = None
