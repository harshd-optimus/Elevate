from pydantic import BaseModel

class QueryRequest(BaseModel):
    user_id: str
    employee_zoho_id: str
    query: str
