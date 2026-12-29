from pydantic import BaseModel,Field,ConfigDict

from schemas.tag_schema import TagResponse

class PostRequest(BaseModel):
    title:str = Field(min_length = 2,max_length = 200)
    content: str = Field(min_length = 1)

class PostResponse(PostRequest):
    id:int
    user_id:int
    model_config = ConfigDict(from_attributes=True)

class PostWithTags(PostResponse):
    tags: list[TagResponse]