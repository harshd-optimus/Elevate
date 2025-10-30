from pydantic import BaseModel

class QueryRequest(BaseModel):
    email_id: str
    query: str
