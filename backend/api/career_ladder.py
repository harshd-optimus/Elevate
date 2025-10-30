from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from azure.cosmos import CosmosClient
from openai import AzureOpenAI
import os
import json
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

# Cosmos DB setup
cosmos_conn = os.getenv("COSMOS_CONN_STRING")
client = CosmosClient.from_connection_string(cosmos_conn)
db = client.get_database_client("optiSkillDB")
optiskill_container = db.get_container_client("optiSkillContainer")
kra_container = db.get_container_client("KRAContainer")

# Azure OpenAI setup
llm_client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    api_version="2024-10-21"
)

# Request model
class CareerRequest(BaseModel):
    email_id: str


@router.post("/api/v1/career/ladder")
async def get_career_ladder(request: CareerRequest):
    """
    Generate AI-based career ladder insight for an employee
    Uses employee details + KRA data for current and next level.
    """
    try:
        employee_query = f"SELECT * FROM c WHERE c.Email = '{request.email_id}'"
        employee_items = list(optiskill_container.query_items(query=employee_query, enable_cross_partition_query=True))
        if not employee_items:
            raise HTTPException(status_code=404, detail="Employee not found")
        employee_data = employee_items[0]

        current_level = employee_data.get("Level")
        if not current_level:
            raise HTTPException(status_code=400, detail="Employee level not found")

        def derive_next_level(level: str):
            try:
                if level.startswith("L") and level.replace("L", "").replace(".", "").isdigit():
                    numeric = float(level[1:])
                    return f"L{numeric + 0.5}".rstrip('0').rstrip('.') if numeric % 1 == 0 else f"L{int(numeric) + 1}"
                else:
                    raise ValueError("Invalid level format")
            except Exception:
                return None

        next_level = derive_next_level(current_level)
        if not next_level:
            raise HTTPException(status_code=400, detail="Could not determine next level")

        kra_query = f"SELECT * FROM c WHERE c.Level IN ('{current_level}', '{next_level}')"
        kra_items = list(kra_container.query_items(query=kra_query, enable_cross_partition_query=True))
        if not kra_items:
            raise HTTPException(status_code=404, detail="KRA data not found for current or next level")

        system_prompt = """
        You are a career growth advisor for an IT organization.
        Based on the employee's skills and KRA data for both current and target levels,
        generate a JSON response showing:
        1. Current Role (title, level, key responsibilities, required skills)
        2. Next Role (title, level, key responsibilities, required skills)
        3. Skill gap (missing_skills, recommendations)
        Ensure output is a valid JSON.
        Levels in organisation:
        L0.5 - Software Engineer Trainee
        L1 - Software Engineer 
        L2 - Senior Software Engineer
        L3 - Technical Lead
        L4 - Solution Architect
        L5 - Associate Director
        L6 - Director
        """

        user_prompt = {
            "employee_details": employee_data,
            "kra_data": kra_items
        }

        # 6️⃣ Call Azure OpenAI
        response = llm_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": json.dumps(user_prompt, indent=2)}
            ],
            temperature=0.6,
            response_format={"type": "json_object"}
        )

        result = json.loads(response.choices[0].message.content)

        # 7️⃣ Add next_level info for transparency
        result["metadata"] = {
            "email_id": request.email_id,
            "current_level": current_level,
            "next_level": next_level
        }

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
