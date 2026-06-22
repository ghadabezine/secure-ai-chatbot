from pydantic import BaseModel
 
 
class UploadResponse(BaseModel):
    filename: str
    status: str
    num_chunks: int
    message: str
 