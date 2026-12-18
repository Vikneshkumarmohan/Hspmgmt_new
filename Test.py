import os
from langchain_openai import ChatOpenAI

import os  
import httpx  
client = httpx.Client(verify=False)

llm = ChatOpenAI(
base_url="https://genailab.tcs.in",
model = "genailab-maas-gpt-5.0",   
api_key="sk-UbDTrGUYHIhJozOf6coupg",
http_client = client 
)

response=llm.invoke("Hi")

print(response)
