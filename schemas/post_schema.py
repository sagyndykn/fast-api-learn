from pydantic import BaseModel,Field,ConfigDict

class PostRequest(BaseModel):
    title:str = Field(min_length = 2,max_length = 200)
    content: str = Field(min_length = 1)

class PostResponse(PostRequest):
    id:int
    user_id:int
    model_config = ConfigDict(from_attributes=True)