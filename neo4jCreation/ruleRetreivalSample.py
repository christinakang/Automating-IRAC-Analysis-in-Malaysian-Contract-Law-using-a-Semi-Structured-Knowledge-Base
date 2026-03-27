# =============================================================================
# ATTRIBUTION NOTICE
# This script uses data derived from a Neo4j knowledge graph built from:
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
import os
import sys


def load_json_file(file_path):
    """Load data from a JSON file"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return json.load(file)
    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON format in file: {file_path}")
        sys.exit(1)


def find_concept_in_data(data, target_concept):
    """Find a concept in the hierarchical data structure"""
    # Search in main concepts
    for concept in data["legalConcepts"]:
        if concept["name"].lower() == target_concept.lower():
            return concept

        # Search in sub concepts
        for sub_concept in concept.get("subConcepts", []):
            if sub_concept["name"].lower() == target_concept.lower():
                return sub_concept

            # Search in sub-sub concepts
            for sub_sub_concept in sub_concept.get("subSubConcepts", []):
                if sub_sub_concept["name"].lower() == target_concept.lower():
                    return sub_sub_concept

    return None


def print_concept_details(concept_data):
    """Print detailed information about a concept and its related entities"""
    concept_name = concept_data["name"]
    cases = concept_data.get("relatedCases", [])
    sections = concept_data.get("relatedSections", [])

    print(f"\n{'=' * 80}")
    print(f"CONCEPT: {concept_name}")
    print(f"{'=' * 80}")

    # Print related sections
    print(f"\nRELATED SECTIONS ({len(sections)}):")
    print(f"{'-' * 80}")

    for i, section in enumerate(sections, 1):
        print(f"{i}. Section ID: {section.get('section_id', 'N/A')}")
        print(f"   Title: {section.get('title', 'N/A')}")

        content = section.get('content', '')
        if content:
            print(f"   Content: {content[:200]}..." if len(content) > 200 else f"   Content: {content}")

        print(f"{'-' * 80}")

    # Print related cases
    print(f"\nRELATED CASES ({len(cases)}):")
    print(f"{'-' * 80}")

    for i, case in enumerate(cases, 1):
        print(f"{i}. Case: {case.get('case_name', 'N/A')}")

        summary = case.get('content_summary', '')
        if summary:
            print(f"   Summary: {summary[:200]}..." if len(summary) > 200 else f"   Summary: {summary}")

        facts = case.get('facts', '')
        if facts:
            print(f"   Facts: {facts[:200]}..." if len(facts) > 200 else f"   Facts: {facts}")

        held = case.get('held', '')
        if held:
            print(f"   Held: {held[:200]}..." if len(held) > 200 else f"   Held: {held}")

        print(f"{'-' * 80}")


def save_to_json(data, filename):
    """Save data to a JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Data saved to {filename}")


def extract_concept_data(json_file_path, target_concepts):
    """Extract data for target concepts from the JSON file"""
    # Load the JSON data
    print(f"Loading data from {json_file_path}...")
    data = load_json_file(json_file_path)

    # Create a directory for individual concept files
    output_dir = "extracted_concepts"
    os.makedirs(output_dir, exist_ok=True)

    # Extract and process data for each target concept
    results = {}

    for concept_name in target_concepts:
        print(f"\nLooking for concept: {concept_name}")

        # Find the concept in the data
        concept_data = find_concept_in_data(data, concept_name)

        if concept_data:
            print(f"Found concept: {concept_name}")

            # Print detailed information
            print_concept_details(concept_data)

            # Add to results
            results[concept_name] = concept_data

            # Save individual result
            safe_filename = concept_name.replace(' ', '_').replace(',', '').replace('/', '_')[:50]
            save_to_json(concept_data, os.path.join(output_dir, f"{safe_filename}.json"))
        else:
            print(f"Concept not found: {concept_name}")

    # Save all results to a single file
    if results:
        save_to_json(results, "extracted_target_concepts.json")
        print("\nAll target concept data saved to extracted_target_concepts.json")
    else:
        print("\nNo concepts were found.")


def main():
    # Default file path (can be overridden by command line argument)
    json_file_path = "legal_concepts_with_relations.json"

    # Allow file path to be specified as command line argument
    if len(sys.argv) > 1:
        json_file_path = sys.argv[1]

    # Target concepts - you can modify this list
    target_concepts = [
        "Breach of Contract",
        "OF CONTRACTS, VOIDABLE CONTRACTS AND VOID AGREEMENTS",
        "What considerations and objects are lawful, and what not",
        "Offer and acceptance",
        "Consideration",
        "Capacity to contract",
        "Free consent",
        "Void agreements",
        "Contingent contracts",
        "Performance of contracts"
    ]

    # Extract data for the target concepts
    extract_concept_data(json_file_path, target_concepts)


if __name__ == "__main__":
    main()