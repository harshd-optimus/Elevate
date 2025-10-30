from fastapi import APIRouter, HTTPException
from models.request_models import QueryRequest
from utilities.cosmos_client import (
    get_employee_skills,
    get_kra_by_level,
    get_conversation_history,
    store_conversation
)
# from services.ai_search_client import query_promotion_policies
from services.llm_client import generate_response

router = APIRouter(prefix="/api/v1", tags=["Career Assistant"])

@router.post("/query")
def query_career_assistant(request: QueryRequest):
    try:
        # Step 1: Fetch employee and KRA data
        employee_data = get_employee_skills(request.employee_zoho_id)
        if not employee_data:
            raise HTTPException(status_code=404, detail="Employee not found")

        kra_data = get_kra_by_level(employee_data["Level"])
        history = get_conversation_history(request.user_id)
        # promotion_docs = query_promotion_policies(request.query)

        # Step 2: Build context prompt
        prompt = f"""
        You are a career guidance assistant(career coach) addressing a user. Use the following data:
        - Employee: {employee_data['FirstName']} {employee_data['LastName']}
        - Level: {employee_data['Level']}
        - Department: {employee_data['Department']}
        - Primary Skills: {', '.join(employee_data['Primary_Skills'])}
        - Secondary Skills: {employee_data['Secondary_Skills']}
        - KRA Requirements: {kra_data['kra']}
       
        - Conversation History: {history}

        Now answer the user's question: {request.query}
        # General Guidelines:
        - If a user greets you, greet them back.
        - If the user asks for your identity, respond that you are a career guidance assistant.
        - The answer should be concise and relevant and summarize key points.
        - Use the data provided above to inform your response.
        - Do not make up information not present in the data.
        """

        # Step 3: Get LLM response
        answer = generate_response(prompt)

        # Step 4: Store conversation
        store_conversation(request.user_id, request.query, answer)

        return {"answer": answer}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
