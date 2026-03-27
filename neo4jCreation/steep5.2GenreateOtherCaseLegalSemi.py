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

import os
import json
import logging
from neo4j import GraphDatabase
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set working directory to script location
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Neo4j connection credentials
URI = os.getenv("NEO4J_URI")
USERNAME = os.getenv("NEO4J_USERNAME")
PASSWORD = os.getenv("NEO4J_PASSWORD")

# Initialize Neo4j driver
driver = GraphDatabase.driver(URI, auth=(USERNAME, PASSWORD))


def clear_legal_semi_labels():
    """
    Removes the 'legalSemi' label from all nodes in the database.
    """
    with driver.session() as session:
        logging.info("Clearing existing legalSemi labels...")
        session.run("""
        MATCH (n:legalConcepts)
        REMOVE n:legalSemi
        """)
        logging.info("All legalSemi labels have been cleared.")


def merge_other_case_nodes_with_concepts(enriched_cases_file):
    """
    Reads the processed_cases_withConcepts.json file and merges case_name, content_summary,
    facts, and held fields into OtherCase nodes in the Neo4j database. Also adds legalConcepts
    as separate nodes, labels them as legalSemi, and builds CASE_CONCEPT_OF relationships.
    Logs all nodes and relationships created, and counts the new ones.
    """
    # Load enriched cases
    with open(enriched_cases_file, "r", encoding="utf-8") as file:
        enriched_cases = json.load(file)

    cases = enriched_cases.get("cases", [])

    new_nodes_count = 0
    new_relationships_count = 0

    with driver.session() as session:
        for case in cases:
            case_name = case.get("case_name", "").strip()
            content_summary = case.get("content_summary", "").strip()
            facts = case.get("facts", "").strip()
            held = case.get("held", "").strip()
            legal_concepts = case.get("legalConcepts", [])

            if case_name:
                # Merge the OtherCase node
                result = session.run("""
                MERGE (oc:OtherCase {case_name: $case_name})
                ON CREATE SET oc.content_summary = $content_summary,
                              oc.facts = $facts,
                              oc.held = $held,
                              oc:legalSemi
                RETURN CASE WHEN oc.content_summary IS NOT NULL THEN false ELSE true END AS created
                """, case_name=case_name, content_summary=content_summary, facts=facts, held=held)

                # Log and count new nodes
                for record in result:
                    if record["created"]:
                        new_nodes_count += 1
                        logging.info(f"Created OtherCase node: {case_name}")

                # Process legal concepts
                for concept in legal_concepts:
                    concept_name = concept.strip()
                    if concept_name:
                        # Merge the legalConcepts node and increment mentions if it exists
                        result = session.run("""
                        MERGE (lc:legalConcepts {name: $concept_name})
                        ON CREATE SET lc.mentions = 1, lc:legalSemi
                        ON MATCH SET lc.mentions = lc.mentions + 1
                        RETURN CASE WHEN lc.mentions IS NOT NULL AND lc.mentions = 1 THEN true ELSE false END AS created
                        """, concept_name=concept_name)

                        # Log and count new nodes
                        for record in result:
                            if record["created"]:
                                new_nodes_count += 1
                                logging.info(f"Created legalConcepts node: {concept_name}")

                        # Create CASE_CONCEPT_OF relationship
                        result = session.run("""
                        MATCH (oc:OtherCase {case_name: $case_name})
                        MATCH (lc:legalConcepts {name: $concept_name})
                        MERGE (oc)-[rel:CASE_CONCEPT_OF]->(lc)
                        RETURN CASE WHEN rel IS NOT NULL THEN true ELSE false END AS created
                        """, case_name=case_name, concept_name=concept_name)

                        # Log and count new relationships
                        for record in result:
                            if record["created"]:
                                new_relationships_count += 1
                                logging.info(
                                    f"Created CASE_CONCEPT_OF relationship between {case_name} and {concept_name}")

    # Log summary
    logging.info(f"Total new nodes created: {new_nodes_count}")
    logging.info(f"Total new relationships created: {new_relationships_count}")

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    enriched_cases_path = "neo4jData/processed_cases_withConcepts.json"  # Path to processed cases file

    try:
        # Clear existing legalSemi labels
        clear_legal_semi_labels()
        # Merge enriched case data and concepts into Neo4j
        merge_other_case_nodes_with_concepts(enriched_cases_path)
    finally:
        # Close Neo4j connection
        driver.close()
