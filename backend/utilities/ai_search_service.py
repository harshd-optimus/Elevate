import os
import json
import requests
from dotenv import load_dotenv
load_dotenv()


AZURE_SEARCH_ENDPOINT = "https://ais-elevate-prod-use2-1.search.windows.net"
AZURE_SEARCH_API_VERSION = "2024-11-01-preview"
AZURE_SEARCH_KEY = "2ZZjX2QusMo3eXz0DaYV5fg9uX9jXVjv96f8vR3BYbAzSeCCtehV"
AZURE_OPENAI_ENDPOINT="https://elevatefoundary.openai.azure.com/"
AZURE_OPENAI_API_KEY="DmMt2K8KUczvv2My5jm6OCM73LFcA87dixaLYKgk6NodSF9Dzy6MJQQJ99BJACHYHv6XJ3w3AAAAACOGIGqO"
EMBEDDING_DEPLOYMENT_NAME="text-embedding-3-small"


# Setup the Payloads header
headers = {'Content-Type': 'application/json','api-key': AZURE_SEARCH_KEY}
params = {'api-version': AZURE_SEARCH_API_VERSION}

BLOB_CONTAINER_NAME="policy-doc"
 
datasource_payload = {
    "name": "elevate-ds",
    "description": "Demo files to demonstrate ai search capabilities.",
    "type": "azureblob",
    "credentials": {
        "connectionString": "DefaultEndpointsProtocol=https;AccountName=elavatestorageaccount42;AccountKey=Uk2GXoaUoy/AzpZeeIN4H6S3HhraW/xIlJvyv4TIelyJWIZwfHmb931HJ6m5ESzskfxEPusy1yFO+AStpsWrAg==;EndpointSuffix=core.windows.net"
    },
    "dataDeletionDetectionPolicy" : {
        "@odata.type" :"#Microsoft.Azure.Search.NativeBlobSoftDeleteDeletionDetectionPolicy"
    },
    "container": {
        "name": BLOB_CONTAINER_NAME
    }
}
r = requests.put(AZURE_SEARCH_ENDPOINT+ "/datasources/" + "elevate-ds",
                 data=json.dumps(datasource_payload), headers=headers, params=params)
print(r.status_code)
print(r.ok)
 
 
# Create an index 
index_payload = {
    "name": "elevate-index",
    "vectorSearch": {
        "algorithms": [
            {
                "name": "use-hnsw",
                "kind": "hnsw",
            }
        ],
        "compressions": [ # Compression (optional)
            {
                "name": "use-scalar",
                "kind": "scalarQuantization",
                "rescoringOptions": {
                    "enableRescoring": "true",
                    "defaultOversampling": 10,
                    "rescoreStorageMethod": "preserveOriginals"
                },
                "scalarQuantizationParameters": {
                    "quantizedDataType": "int8"
                },
                "truncationDimension": 1024
            },
            {
                "name": "use-binary",
                "kind": "binaryQuantization",
                "rescoringOptions": {
                    "enableRescoring": "true",
                    "defaultOversampling": 10,
                    "rescoreStorageMethod": "preserveOriginals"
                },
                "truncationDimension": 1024
            }
        ],
       
        "vectorizers": [
            {
                "name": "use-openai",
                "kind": "azureOpenAI",
                "azureOpenAIParameters": {
                    "resourceUri": AZURE_OPENAI_ENDPOINT,
                    "apiKey": AZURE_OPENAI_API_KEY,
                    "deploymentId": EMBEDDING_DEPLOYMENT_NAME,
                    "modelName": EMBEDDING_DEPLOYMENT_NAME
                }
            }
        ],
        "profiles": [
           {
                "name": "vector-profile-hnsw-scalar",
                "compression": "use-scalar",
                "algorithm": "use-hnsw",
                "vectorizer": "use-openai"
           },
           {
                "name": "vector-profile-hnsw-binary",
                "compression": "use-binary",
                "algorithm": "use-hnsw",
                "vectorizer": "use-openai"
           }
         ]
    },
    "semantic": {
        "configurations": [
            {
                "name": "my-semantic-config",
                "prioritizedFields": {
                    "titleField": {
                        "fieldName": "title"
                    },
                    "prioritizedContentFields": [
                        {
                            "fieldName": "chunk"
                        }
                    ],
                    "prioritizedKeywordsFields": []
                }
            }
        ]
    },
    "fields": [
        {"name": "id", "type": "Edm.String", "key": "true", "analyzer": "keyword", "searchable": "true", "retrievable": "true", "sortable": "false", "filterable": "false","facetable": "false"},
        {"name": "ParentKey", "type": "Edm.String", "searchable": "true", "retrievable": "true", "facetable": "false", "filterable": "true", "sortable": "false"},
        {"name": "title", "type": "Edm.String", "searchable": "true", "retrievable": "true", "facetable": "false", "filterable": "true", "sortable": "false"},
        {"name": "name", "type": "Edm.String", "searchable": "true", "retrievable": "true", "sortable": "false", "filterable": "false", "facetable": "false"},
        {"name": "location", "type": "Edm.String", "searchable": "true", "retrievable": "true", "sortable": "false", "filterable": "false", "facetable": "false"},  
        {"name": "chunk","type": "Edm.String", "searchable": "true", "retrievable": "true", "sortable": "false", "filterable": "false", "facetable": "false"},
        {
            "name": "chunkVector",
            "type": "Collection(Edm.Single)",
            "dimensions": 1536, # IMPORTANT: Make sure these dimmensions match your embedding model name
            "vectorSearchProfile": "vector-profile-hnsw-scalar",
            "searchable": "true",
            "retrievable": "false",
            "filterable": "false",
            "sortable": "false",
            "facetable": "false",
            "stored": "false" # Compression (optional)
        }
    ]
}
 
r = requests.put(AZURE_SEARCH_ENDPOINT + "/indexes/" + "elevate-index",
                 data=json.dumps(index_payload), headers=headers, params=params)
print(r.status_code)
print(r.ok)
print(r.text)
 
 
# Create a skillset
skillset_payload = {
    "name": "elevate-skillset",
    "description": "e2e Skillset for RAG - Files",
    "skills":
    [
        {
            "@odata.type": "#Microsoft.Skills.Vision.OcrSkill",
            "description": "Extract text (plain and structured) from image.",
            "context": "/document/normalized_images/*",
            "defaultLanguageCode": "en",
            "detectOrientation": True,
            "inputs": [
                {
                  "name": "image",
                  "source": "/document/normalized_images/*"
                }
            ],
                "outputs": [
                {
                  "name": "text",
                  "targetName" : "images_text"
                }
            ]
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.MergeSkill",
            "description": "Create merged_text, which includes all the textual representation of each image inserted at the right location in the content field. This is useful for PDF and other file formats that supported embedded images.",
            "context": "/document",
            "insertPreTag": " ",
            "insertPostTag": " ",
            "inputs": [
                {
                  "name":"text", "source": "/document/content"
                },
                {
                  "name": "itemsToInsert", "source": "/document/normalized_images/*/images_text"
                },
                {
                  "name":"offsets", "source": "/document/normalized_images/*/contentOffset"
                }
            ],
            "outputs": [
                {
                  "name": "mergedText",
                  "targetName" : "merged_text"
                }
            ]
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.SplitSkill",
            "context": "/document",
            "textSplitMode": "pages",  # although it says "pages" it actally means chunks, not actual pages
            "maximumPageLength": 2000, # 5000 characters is default and a good choice
            "pageOverlapLength": 200,  # 15% overlap among chunks
            "defaultLanguageCode": "en",
            "inputs": [
                {
                    "name": "text",
                    "source": "/document/merged_text"
                }
            ],
            "outputs": [
                {
                    "name": "textItems",
                    "targetName": "chunks"
                }
            ]
        },
        {
            "@odata.type": "#Microsoft.Skills.Text.AzureOpenAIEmbeddingSkill",
            "description": "Azure OpenAI Embedding Skill",
            "context": "/document/chunks/*",
            "resourceUri": AZURE_OPENAI_ENDPOINT,
            "apiKey": AZURE_OPENAI_API_KEY,
            "deploymentId": EMBEDDING_DEPLOYMENT_NAME,
            "modelName": EMBEDDING_DEPLOYMENT_NAME,
            "inputs": [
                {
                    "name": "text",
                    "source": "/document/chunks/*"
                }
            ],
            "outputs": [
                {
                    "name": "embedding",
                    "targetName": "vector"
                }
            ]
        }
    ],
    "indexProjections": {
        "selectors": [
            {
                "targetIndexName": "elevate-index",
                "parentKeyFieldName": "ParentKey",
                "sourceContext": "/document/chunks/*",
                "mappings": [
                    {
                        "name": "title",
                        "source": "/document/title"
                    },
                    {
                        "name": "name",
                        "source": "/document/name"
                    },
                    {
                        "name": "location",
                        "source": "/document/location"
                    },
                    {
                        "name": "chunk",
                        "source": "/document/chunks/*"
                    },
                    {
                        "name": "chunkVector",
                        "source": "/document/chunks/*/vector"
                    }
                ]
            }
        ],
        "parameters": {
            "projectionMode": "skipIndexingParentDocuments"
        }
    }
}

r = requests.put(AZURE_SEARCH_ENDPOINT + "/skillsets/" + "elevate-skillset",
                 data=json.dumps(skillset_payload), headers=headers, params=params)
print(r.status_code)
print(r.ok)

 
 
# Create an indexer
indexer_payload = {
    "name": "elevate-indexer",
    "dataSourceName": "elevate-ds",
    "targetIndexName": "elevate-index",
    "skillsetName": "elevate-skillset",
    "schedule" : { "interval" : "PT30M"},
    "fieldMappings": [
        {
          "sourceFieldName" : "metadata_title",
          "targetFieldName" : "title"
        },
        {
          "sourceFieldName" : "metadata_storage_name",
          "targetFieldName" : "name"
        },
        {
          "sourceFieldName" : "metadata_storage_path",
          "targetFieldName" : "location"
        }
    ],
    "outputFieldMappings":[],
    "parameters":
    {
        "maxFailedItems": -1,
        "maxFailedItemsPerBatch": -1,
        "configuration":
        {
            "dataToExtract": "contentAndMetadata",
            "imageAction": "generateNormalizedImages"
        }
    }
}

r = requests.put(AZURE_SEARCH_ENDPOINT + "/indexers/" + "elevate-indexer",
                 data=json.dumps(indexer_payload), headers=headers, params=params)
print(r.status_code)
print(r.text)
print(r.ok)