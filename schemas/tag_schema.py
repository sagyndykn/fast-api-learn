

from pydantic import ConfigDict,BaseModel,Field


class TagRequest(BaseModel):
    name: str = Field(min_length=1,max_length=50)

class TagResponse(TagRequest):
    id:int
    model_config = ConfigDict(from_attributes=True)