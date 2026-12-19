"""
mcp_cyber_tools_server.py

FastMCP server exposing five cybersecurity tools over Streamable HTTP:
1. CIS RAG (calls an existing RAG API on port 8000)
2. NVD CVE Lookup
3. CISA KEV Lookup
4. MITRE ATT&CK Lookup
5. EPSS Lookup

Requirements:
    pip install fastmcp requests

Run separately in a terminal:
    python mcp_cyber_tools_server.py
"""

import os
import requests
from fastmcp import FastMCP

mcp = FastMCP("Cyber Security MCP Server")

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

RAG_API_URL = "http://localhost:8000/ask"

KEY_PATH = r"E:\Lenovo Ideapad 330\company-material\digital-workforce-transformation\ai-upskill-9\key-vault\nvd-database\api.key"
if os.path.exists(KEY_PATH):
    with open(KEY_PATH) as f:
        NVD_API_KEY = f.read().strip()
else:
    NVD_API_KEY = os.environ.get("NVD_API_KEY", "")


# ---------------------------------------------------------------------
# Tool 1 : CIS RAG
# ---------------------------------------------------------------------

@mcp.tool
def query_rag(question: str) -> str:
    """
    Query the CIS Policy Intelligence RAG system.
    Use this tool to retrieve answers from CIS policy documents.
    Input should be a natural language question.
    """
    try:
        response = requests.post(
            RAG_API_URL,
            json={"query": question},
            timeout=60,
        )
        response.raise_for_status()
        result = response.json()
        return result["answer"]
    except requests.exceptions.RequestException as e:
        return f"RAG API error: {str(e)}"


# ---------------------------------------------------------------------
# Tool 2 : NVD CVE Lookup
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cve(keyword: str) -> str:
    """Search NVD for CVEs matching a keyword."""
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    headers = {}
    if NVD_API_KEY:
        headers["apiKey"] = NVD_API_KEY

    r = requests.get(
        url,
        params={"keywordSearch": keyword, "resultsPerPage": 5},
        headers=headers,
        timeout=30,
    )
    r.raise_for_status()

    vulns = r.json().get("vulnerabilities", [])
    if not vulns:
        return "No CVEs found."

    output = []
    for item in vulns:
        cve = item["cve"]
        output.append(
            f"CVE: {cve['id']}\n"
            f"Description:\n{cve['descriptions'][0]['value']}\n"
        )

    return "\n".join(output)


# ---------------------------------------------------------------------
# Tool 3 : CISA KEV
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cisa_kev(keyword: str) -> str:
    """Search CISA Known Exploited Vulnerabilities."""
    url = (
        "https://www.cisa.gov/sites/default/files/"
        "feeds/known_exploited_vulnerabilities.json"
    )

    r = requests.get(url, timeout=30)
    r.raise_for_status()
    data = r.json()

    results = []
    for item in data["vulnerabilities"]:
        searchable = (
            item["vendorProject"]
            + item["product"]
            + item["shortDescription"]
        ).lower()

        if keyword.lower() in searchable:
            results.append(
                f"CVE: {item['cveID']}\n"
                f"Vendor: {item['vendorProject']}\n"
                f"Product: {item['product']}\n"
                f"Description:\n{item['shortDescription']}\n"
                f"Required Action:\n{item['requiredAction']}\n"
            )

    return "\n".join(results) if results else "No KEV entries found."


# ---------------------------------------------------------------------
# Tool 4 : MITRE ATT&CK
# ---------------------------------------------------------------------

@mcp.tool
def lookup_attack(keyword: str) -> str:
    """Search MITRE ATT&CK techniques."""
    url = (
        "https://raw.githubusercontent.com/mitre/cti/master/"
        "enterprise-attack/enterprise-attack.json"
    )

    r = requests.get(url, timeout=60)
    r.raise_for_status()
    data = r.json()

    results = []
    for obj in data["objects"]:
        if obj.get("type") != "attack-pattern":
            continue

        if keyword.lower() in obj.get("name", "").lower():
            results.append(
                f"Technique:\n{obj['name']}\n"
                f"Description:\n{obj.get('description', '')[:500]}\n"
            )

    return "\n".join(results[:5]) if results else "No ATT&CK technique found."


# ---------------------------------------------------------------------
# Tool 5 : EPSS
# ---------------------------------------------------------------------

@mcp.tool
def lookup_epss(cve: str) -> str:
    """Retrieve the EPSS score for a CVE."""
    url = f"https://api.first.org/data/v1/epss?cve={cve}"

    r = requests.get(url, timeout=20)
    r.raise_for_status()
    data = r.json()

    if not data["data"]:
        return "No EPSS score available."

    result = data["data"][0]
    return (
        f"CVE:\n{result['cve']}\n\n"
        f"EPSS Score:\n{result['epss']}\n\n"
        f"Percentile:\n{result['percentile']}\n"
    )


if __name__ == "__main__":
    # Runs Streamable HTTP MCP endpoint at http://127.0.0.1:8001/mcp
    mcp.run(transport="streamable-http", host="127.0.0.1", port=8001)