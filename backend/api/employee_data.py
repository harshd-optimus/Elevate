from fastapi import APIRouter, HTTPException
from azure.cosmos import CosmosClient
import os
from dotenv import load_dotenv
load_dotenv()
router = APIRouter(prefix="/api/v1/employee", tags=["Employee"])

# Cosmos Config
COSMOS_CONNECTION_STRING = os.getenv("COSMOS_CONN_STRING")
DATABASE_NAME = "optiSkillDB"
CONTAINER_NAME = "optiSkillContainer"

# Initialize Cosmos Client
client = CosmosClient.from_connection_string(COSMOS_CONNECTION_STRING)
database = client.get_database_client(DATABASE_NAME)
container = database.get_container_client(CONTAINER_NAME)


# -------------------------------
# 1️⃣ Get Employee Profile by Email
# -------------------------------
@router.get("/profile/{email}")
def get_employee_profile(email: str):
    query = f"SELECT * FROM c WHERE c.Email = @email"
    params = [{"name": "@email", "value": email}]
    items = list(container.query_items(query=query, parameters=params, enable_cross_partition_query=True))

    if not items:
        raise HTTPException(status_code=404, detail="Employee not found")

    employee = items[0]
    return {
        "FirstName": employee.get("FirstName"),
        "LastName": employee.get("LastName"),
        "Email": employee.get("Email"),
        "Level": employee.get("Level"),
        "Department": employee.get("Department"),
        "Business_Unit": employee.get("Business_Unit"),
        "Location": employee.get("Location"),
        "Primary_Skills": employee.get("Primary_Skills"),
        "Secondary_Skills": employee.get("Secondary_Skills")
    }


# -------------------------------
# 2️⃣ Update (Edit) Skills
# -------------------------------
@router.put("/update-skills/{email}")
def update_skills(email: str, data: dict):
    query = f"SELECT * FROM c WHERE c.Email = @email"
    params = [{"name": "@email", "value": email}]
    items = list(container.query_items(query=query, parameters=params, enable_cross_partition_query=True))

    if not items:
        raise HTTPException(status_code=404, detail="Employee not found")

    employee = items[0]
    employee_id = employee["id"]

    # Update skills
    if "Primary_Skills" in data:
        employee["Primary_Skills"] = data["Primary_Skills"]
    if "Secondary_Skills" in data:
        employee["Secondary_Skills"] = data["Secondary_Skills"]

    # Upsert back to Cosmos
    container.upsert_item(employee)
    return {"message": "Skills updated successfully", "employee_id": employee_id}


