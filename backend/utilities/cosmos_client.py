from azure.cosmos import CosmosClient
import os

COSMOS_CONN = os.getenv("COSMOS_CONN_STRING")
SKILL_DB = "optiSkillDB"
SKILL_CONTAINER = "optiSkillContainer"
KRA_CONTAINER = "KRAContainer"
CHAT_HISTORY_CONTAINER = "conversation_history"

cosmos_client = CosmosClient.from_connection_string(COSMOS_CONN)
database = cosmos_client.get_database_client(SKILL_DB)

def get_container(name):
    return database.get_container_client(name)

def get_employee_skills(employee_id: str):
    container = get_container(SKILL_CONTAINER)
    query = f"SELECT * FROM c WHERE c.Employee_Zoho_ID = '{employee_id}'"
    items = list(container.query_items(query=query, enable_cross_partition_query=True))
    return items[0] if items else None

def get_kra_by_level(level: str):
    container = get_container(KRA_CONTAINER)
    query = f"SELECT * FROM c WHERE c.Level = '{level}'"
    items = list(container.query_items(query=query, enable_cross_partition_query=True))
    return items[0] if items else None

def get_conversation_history(user_id: str):
    container = get_container(CHAT_HISTORY_CONTAINER)
    query = f"SELECT * FROM c WHERE c.user_id = '{user_id}' ORDER BY c.timestamp DESC OFFSET 0 LIMIT 5"
    return list(container.query_items(query=query, enable_cross_partition_query=True))

def store_conversation(user_id, query, response):
    container = get_container(CHAT_HISTORY_CONTAINER)
    import uuid, datetime
    item = {
        "id": str(uuid.uuid4()),
        "user_id": user_id,
        "query": query,
        "response": response,
        "timestamp": datetime.datetime.utcnow().isoformat()
    }
    container.create_item(item)
