"""
Agent Direct — Calls Azure OpenAI directly (no Databricks governance)
This simulates an agent running anywhere (Azure App Service, local machine, etc.)

To run locally:
    pip install openai
    export AZURE_OPENAI_API_KEY="<your key from Foundry portal → Azure OpenAI tab>"
    python agent_direct.py

To run in a Databricks notebook:
    Comment out the "Running locally" section and uncomment the "Running in Databricks notebook" section.
"""

import os
import time
from openai import AzureOpenAI

# --- Running locally ---
client = AzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version="2024-10-21",
    azure_endpoint="https://<your-resource>.openai.azure.com"  # REPLACE with your Azure OpenAI endpoint URL (no trailing slash)
)

# --- Running in Databricks notebook (uncomment below, comment out above) ---
# client = AzureOpenAI(
#     api_key=dbutils.secrets.get(scope="<your-scope>", key="<your-key>"),
#     api_version="2024-10-21",
#     azure_endpoint="https://<your-resource>.openai.azure.com"  # REPLACE with your Azure OpenAI endpoint URL
# )

SYSTEM_PROMPT = """You are an IT support triage agent. 
Classify each ticket into exactly one category: Hardware, Software, Network, Access, or Other.
Respond with just the category name, nothing else."""

def triage_ticket(ticket: str) -> str:
    response = client.chat.completions.create(
        model="gpt-4o",  # REPLACE with your Azure OpenAI deployment name
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": ticket}
        ],
        max_tokens=10
    )
    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    tickets = [
        "My laptop screen is flickering",
        "Can't connect to VPN from home",
        "Need access to the Salesforce dashboard",
        "Excel crashes when opening large files",
        "Printer on floor 3 is jammed",
        "My password expired and I can't reset it",
        "Monitor won't turn on",
        "Slack is running very slow today",
        "Need access to the GitHub repo",
        "Keyboard stopped responding",
        "WiFi keeps dropping in conference room B",
        "Can't install VS Code on my machine",
        "Badge reader at the front door isn't working",
        "Outlook freezes every time I open it",
        "Need admin rights to deploy to production",
    ]

    print("=" * 60)
    print("AGENT MODE: Direct to Azure OpenAI (no governance)")
    print("=" * 60)

    start = time.time()
    for i, ticket in enumerate(tickets, 1):
        category = triage_ticket(ticket)
        print(f"  [{i:2d}/15] {ticket}")
        print(f"          → {category}")

    elapsed = time.time() - start
    print(f"\nCompleted: 15/15 tickets in {elapsed:.1f}s")
    print("Rate limited: 0")
    print("Logged to Unity Catalog: No")
    print("Usage tracked: No")
