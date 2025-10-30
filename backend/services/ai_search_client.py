# from azure.core.credentials import AzureKeyCredential
# from azure.search.documents import SearchClient
# import os

# endpoint = os.getenv("AZURE_SEARCH_ENDPOINT")
# key = os.getenv("AZURE_SEARCH_KEY")
# index_name = os.getenv("PROMOTION_POLICY_INDEX")

# def query_promotion_policies(query_text: str):
#     search_client = SearchClient(endpoint=endpoint, index_name=index_name, credential=AzureKeyCredential(key))
#     results = search_client.search(search_text=query_text, top=3)
#     return [r["content"] for r in results]
