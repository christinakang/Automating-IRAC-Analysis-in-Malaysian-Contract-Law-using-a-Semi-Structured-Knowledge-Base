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
import os
from openai import AzureOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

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
            model="courtcase",  # Model deployment name
            messages=[{"role": "user", "content": prompt}]
        )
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

# Generate prompt for LLM
def generate_prompt(case_data):
    """
    Generates a prompt for the GPT model based on case details.
    :param case_data: Dictionary containing case details.
    :return: Generated prompt.
    """
    return (
        f"You are a legal professional. Based on the case information provided below, "
        f"generate a JSON list of legal concepts relevant to the case.\n\n"
        f"Case Name: {case_data['case_name']}\n\n"
        f"Facts: {case_data['facts']}\n\n"
        f"Held: {case_data['held']}\n\n"
        f"The output should be a pure JSON list of legal concepts."
    )

# Postprocess LLM output
def postprocess_llm_output(llm_output):
    """
    Processes the LLM output to extract a JSON list of legal concepts.
    If parsing fails, the raw output is returned in a dictionary under 'unparsed_content'.
    :param llm_output: Raw LLM output as a string.
    :return: JSON list of legal concepts or a dictionary with 'unparsed_content'.
    """
    if llm_output:
        try:
            # Clean the string to remove code block markers or extra formatting
            cleaned_output = llm_output.strip().replace("```json", "").replace("```", "").strip()
            # Attempt to parse the cleaned string as JSON
            parsed_output = json.loads(cleaned_output)

            if isinstance(parsed_output, list):
                # Return if it's a valid list
                return parsed_output
            elif isinstance(parsed_output, dict):
                # If it's a dictionary, wrap it in a list
                logging.info("LLM output is a dictionary. Wrapping it in a list.")
                return [parsed_output]
            else:
                # Unexpected type, return raw content
                logging.warning("Unexpected parsed output type. Returning raw content.")
                return {"unparsed_content": llm_output}

        except json.JSONDecodeError as e:
            # Log parsing errors
            logging.error(f"JSON parsing error: {e}. Returning raw output.")
            return {"unparsed_content": llm_output}

    # If the output is empty or None, return a fallback
    logging.warning("LLM output is empty. Returning fallback.")
    return {"unparsed_content": "No output provided by LLM."}
# Process cases
def process_cases(input_file, output_file):
    """
    Reads enriched_casesv1.json, processes each case with LLM, and merges legal concepts back.
    :param input_file: Path to the input JSON file.
    :param output_file: Path to save the updated JSON file.
    """
    with open(input_file, "r", encoding="utf-8") as file:
        data = json.load(file)

    for case in data["cases"]:
        prompt = generate_prompt(case)
        llm_output = ask_llm_gpt(prompt)
        legal_concepts = postprocess_llm_output(llm_output)
        case["legalConcepts"] = legal_concepts  # Add processed legal concepts to case

    # Save the updated JSON
    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)
    logging.info("Processed cases saved to %s", output_file)

# Main Execution
if __name__ == "__main__":
    input_file = "enriched_cases.json"
    output_file = "processed_cases_withConcepts.json"
    process_cases(input_file, output_file)
