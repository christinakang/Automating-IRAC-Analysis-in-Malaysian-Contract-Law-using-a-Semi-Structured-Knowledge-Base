# =============================================================================
# ATTRIBUTION NOTICE
# This script constructs a Neo4j knowledge graph using content derived from:
#
#   Trakic, A., Ramasamy, N., Sum, C. Y., Andrews, P. L., Murugan, S. B.,
#   Vijayganesh, P., & Chandran, K. (2022). Law for Business. Thomson Reuters.
#
# The textbook content (interpretations, illustrations, legal concept hierarchy,
# and paragraph references) is proprietary and protected by copyright.
# If you use this code or the resulting knowledge base, you MUST:
#   1. Cite the original book above.
#   2. Purchase a legitimate copy of the book — do NOT reproduce its content
#      without authorisation from the publisher (Thomson Reuters).
#
# The statutory text from the Contracts Act 1950 is public legislation of Malaysia.
# =============================================================================

import json
import logging
from openai import AzureOpenAI
import os
from dotenv import load_dotenv

load_dotenv()
# Function to send prompt to AzureOpenAI
def ask_llm_gpt(prompt):
    """
    Sends a prompt to the GPT model using AzureOpenAI.
    :param prompt: The prompt to send to the model.
    :return: Response from the LLM.
    """
    client = AzureOpenAI(
        api_key=os.getenv("AZURE_OPENAI_API_KEY"),
        api_version="2024-02-01",
        azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
    )
    try:
        logging.info("Sending prompt to GPT model...")
        response = client.chat.completions.create(
            model="courtcase",  # model = "deployment_name".
            messages=[{"role": "user", "content": prompt}]
        )
        # Check if choices exist in response
        if response and len(response.choices) > 0:
            result = response.choices[0].message.content
        else:
            result = None
            logging.error("Unexpected GPT response structure: %s", response)
        logging.info("LLM result: %s", result)
        return result
    except Exception as e:
        logging.error(f"Failed to get a response from GPT: {e}")
        return None

# Function to parse JSON-like string from LLM
def parse_json_string(json_string):
    """Parses a JSON-like string and returns a Python object."""
    if json_string:
        try:
            json_string = json_string.strip().replace("```json", "").replace("```", "").strip()
            return json.loads(json_string)
        except json.JSONDecodeError:
            logging.warning("JSON parsing error; attempting relaxed parsing.")
            return {"unparsed_content": json_string}
    return {}

# Function to generate detailed case information
def generate_case_details(case_name):
    """
    Generates detailed case information in enforced JSON format using LLM.
    """
    prompt = (
        f"You are a legal expert. Please provide comprehensive details for the case '{case_name}', "
        "in the following JSON format:\n\n"
        "```json\n"
        "{\n"
        "  \"case_name\": \"<Case Name>\",\n"
        "  \"content_summary\": \"<Content Summary>\",\n"
        "  \"facts\": \"<Key Facts>\",\n"
        "  \"held\": \"<Court's Decision and Reasoning>\"\n"
        "}\n"
        "```\n\n"
        "Ensure the output strictly adheres to this JSON format."
    )
    raw_response = ask_llm_gpt(prompt)
    return parse_json_string(raw_response)

# Function to enrich cases and save the enriched data
def enrich_cases(input_file, output_file):
    """
    Enrich cases with detailed information and save to a new JSON file.
    """
    with open(input_file, 'r') as file:
        data = json.load(file)

    enriched_cases = []
    for case in data.get("cases", []):
        case_name = case.get("casename")
        if case_name:
            logging.info(f"Generating details for case: {case_name}")
            details = generate_case_details(case_name)
            enriched_case = {**case, **details}  # Merge original and generated details
            enriched_cases.append(enriched_case)

    data["cases"] = enriched_cases

    with open(output_file, 'w') as file:
        json.dump(data, file, indent=4)

    logging.info(f"Enriched cases saved to {output_file}")

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    input_path = "neo4jData/merged_cases.json"
    output_path = "neo4jData/enriched_cases.json"
    logging.basicConfig(level=logging.INFO)
    enrich_cases(input_path, output_path)
