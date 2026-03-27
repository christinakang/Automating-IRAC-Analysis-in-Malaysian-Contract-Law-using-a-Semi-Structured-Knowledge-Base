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
import statistics

# Load environment variables
load_dotenv()

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('neo4j_extraction.log'),
        logging.StreamHandler()
    ]
)


class Neo4jExtractor:
    def __init__(self):
        # Get Neo4j credentials from environment variables
        self.uri = os.getenv("NEO4J_URI")
        self.username = os.getenv("NEO4J_USERNAME")
        self.password = os.getenv("NEO4J_PASSWORD")
        self.driver = None

    def connect(self):
        """Connect to Neo4j database"""
        try:
            self.driver = GraphDatabase.driver(self.uri, auth=(self.username, self.password))
            self.driver.verify_connectivity()
            logging.info("Connected to Neo4j database")
        except Exception as e:
            logging.error(f"Failed to connect to Neo4j: {str(e)}")
            raise

    def close(self):
        """Close the Neo4j connection"""
        if self.driver:
            self.driver.close()
            logging.info("Neo4j connection closed")

    def execute_query(self, query, parameters=None):
        """Execute a query and return the results"""
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return list(result)

    def explore_database_structure(self):
        """Explore the database structure to understand relationships"""
        # Get node labels
        node_labels_query = """
        MATCH (n)
        RETURN DISTINCT labels(n) as labels, count(*) as count
        """
        node_labels = self.execute_query(node_labels_query)

        # Get relationship types
        rel_types_query = """
        MATCH ()-[r]->()
        RETURN DISTINCT type(r) as relType, count(*) as count
        ORDER BY count DESC
        """
        rel_types = self.execute_query(rel_types_query)

        print("\n=== Database Structure ===")
        print("Node labels:")
        for record in node_labels:
            print(f"  {record['labels']}: {record['count']} nodes")

        print("\nRelationship types:")
        for record in rel_types:
            print(f"  {record['relType']}: {record['count']} relationships")

        # Sample of OtherCase nodes to check structure
        other_case_query = """
        MATCH (oc:OtherCase)
        RETURN oc LIMIT 1
        """
        case_nodes = self.execute_query(other_case_query)
        if case_nodes:
            print("\nSample OtherCase node properties:")
            case_props = dict(case_nodes[0]['oc'])
            for key, value in case_props.items():
                print(f"  {key}: {type(value).__name__}{' (sample: ' + str(value)[:50] + '...)' if value else ''}")

        # Check for relationships involving cases
        case_rels_query = """
        MATCH (oc:OtherCase)-[r]-()
        RETURN DISTINCT type(r) as relType, count(*) as count
        ORDER BY count DESC
        """
        case_rels = self.execute_query(case_rels_query)

        print("\nRelationships involving OtherCase nodes:")
        for record in case_rels:
            print(f"  {record['relType']}: {record['count']} relationships")

        return {
            "node_labels": node_labels,
            "rel_types": rel_types,
            "case_rels": case_rels
        }

    def get_all_legal_concepts(self):
        """Get all legal concepts from the database"""
        concepts = []
        query = """
        MATCH (c:legalConcepts)
        RETURN c.name AS name
        ORDER BY c.name
        """

        result = self.execute_query(query)
        for record in result:
            concept_name = record["name"]
            if concept_name and isinstance(concept_name, str):  # Skip empty concept names
                concepts.append(concept_name)

        logging.info(f"Retrieved {len(concepts)} legal concepts from Neo4j")
        return concepts

    def get_concept_hierarchy(self):
        """Get the concept hierarchy using bidirectional queries"""
        hierarchy = {}

        # Get all relationships between concepts
        concept_rels_query = """
        MATCH (c1:legalConcepts)-[r]-(c2:legalConcepts)
        WHERE type(r) IN ['SUB_CONCEPT_OF', 'SUB_SUB_CONCEPT_OF']
        RETURN c1.name AS concept1, type(r) AS relType, c2.name AS concept2
        """

        result = self.execute_query(concept_rels_query)

        # Process relationships to build hierarchy
        for record in result:
            concept1 = record['concept1']
            concept2 = record['concept2']
            rel_type = record['relType']

            if not concept1 or not concept2:
                continue

            if rel_type == 'SUB_CONCEPT_OF':
                # c1 is a sub-concept of c2
                sub_concept = concept1
                main_concept = concept2

                if main_concept not in hierarchy:
                    hierarchy[main_concept] = {"subConcepts": {}}

                hierarchy[main_concept]["subConcepts"][sub_concept] = {"subSubConcepts": {}}

            elif rel_type == 'SUB_SUB_CONCEPT_OF':
                # c1 is a sub-sub-concept of c2
                sub_sub_concept = concept1
                sub_concept = concept2

                # Find the main concept that contains this sub concept
                for main_name, main_data in hierarchy.items():
                    if sub_concept in main_data["subConcepts"]:
                        main_data["subConcepts"][sub_concept]["subSubConcepts"][sub_sub_concept] = {}

        logging.info(f"Retrieved concept hierarchy with {len(hierarchy)} main concepts")
        return hierarchy

    def get_related_cases_for_concept(self, concept_name):
        """Get related cases for a specific legal concept using multiple query strategies"""
        cases = []
        seen_case_names = set()

        # Strategy 1: Direct CASE_CONCEPT_OF relationship
        direct_query = """
        MATCH (c:legalConcepts {name: $concept_name})<-[:CASE_CONCEPT_OF]-(oc:OtherCase)
        RETURN DISTINCT oc.case_name AS case_name, 
               oc.content_summary AS content_summary,
               oc.facts AS facts,
               oc.held AS held
        """

        result = self.execute_query(direct_query, {"concept_name": concept_name})
        for record in result:
            case_name = record["case_name"]
            if case_name and case_name not in seen_case_names:
                seen_case_names.add(case_name)
                case = {
                    "case_name": case_name,
                    "content_summary": record["content_summary"] or "",
                    "facts": record["facts"] or "",
                    "held": record["held"] or ""
                }
                cases.append(case)

        # Strategy 2: Bidirectional relationship
        bidirectional_query = """
        MATCH (c:legalConcepts {name: $concept_name})-[:CASE_CONCEPT_OF]-(oc:OtherCase)
        RETURN DISTINCT oc.case_name AS case_name, 
               oc.content_summary AS content_summary,
               oc.facts AS facts,
               oc.held AS held
        """

        result = self.execute_query(bidirectional_query, {"concept_name": concept_name})
        for record in result:
            case_name = record["case_name"]
            if case_name and case_name not in seen_case_names:
                seen_case_names.add(case_name)
                case = {
                    "case_name": case_name,
                    "content_summary": record["content_summary"] or "",
                    "facts": record["facts"] or "",
                    "held": record["held"] or ""
                }
                cases.append(case)

        # Strategy 3: Through intermediate nodes (up to 2 hops)
        path_query = """
        MATCH p = (c:legalConcepts {name: $concept_name})-[*1..2]-(oc:OtherCase)
        RETURN DISTINCT oc.case_name AS case_name, 
               oc.content_summary AS content_summary,
               oc.facts AS facts,
               oc.held AS held
        """

        result = self.execute_query(path_query, {"concept_name": concept_name})
        for record in result:
            case_name = record["case_name"]
            if case_name and case_name not in seen_case_names:
                seen_case_names.add(case_name)
                case = {
                    "case_name": case_name,
                    "content_summary": record["content_summary"] or "",
                    "facts": record["facts"] or "",
                    "held": record["held"] or ""
                }
                cases.append(case)

        return cases

    def get_related_sections_for_concept(self, concept_name):
        """Get related sections for a specific legal concept using multiple query strategies"""
        sections = []
        seen_section_ids = set()

        # Strategy 1: Direct HAS_TITLE or HAS_CHAPTER relationships
        direct_query = """
        // Check for direct relationships in both directions
        MATCH (c:legalConcepts {name: $concept_name})-[:HAS_TITLE|HAS_CHAPTER]-(s:contract_law_section)
        RETURN DISTINCT s.section_id AS section_id, s.title AS title, s.content AS content

        UNION

        MATCH (s:contract_law_section)-[:HAS_TITLE|HAS_CHAPTER]-(c:legalConcepts {name: $concept_name})
        RETURN DISTINCT s.section_id AS section_id, s.title AS title, s.content AS content
        """

        result = self.execute_query(direct_query, {"concept_name": concept_name})
        for record in result:
            section_id = record["section_id"]
            if section_id and section_id not in seen_section_ids:
                seen_section_ids.add(section_id)
                section = {
                    "section_id": section_id,
                    "title": record["title"] or "",
                    "content": record["content"] or ""
                }
                sections.append(section)

        # Strategy 2: Through interpretations
        interp_query = """
        // Path through interpretations, checking both directions
        MATCH (c:legalConcepts {name: $concept_name})-[:CONCEPT_OF_INTERPRETATION]-(i:Interpretation)-[:MENTIONS_SECTION]-(s:contract_law_section)
        RETURN DISTINCT s.section_id AS section_id, s.title AS title, s.content AS content
        """

        result = self.execute_query(interp_query, {"concept_name": concept_name})
        for record in result:
            section_id = record["section_id"]
            if section_id and section_id not in seen_section_ids:
                seen_section_ids.add(section_id)
                section = {
                    "section_id": section_id,
                    "title": record["title"] or "",
                    "content": record["content"] or ""
                }
                sections.append(section)

        # Strategy 3: Path finding (up to 3 hops)
        path_query = """
        // General path finding with up to 3 hops
        MATCH p = (c:legalConcepts {name: $concept_name})-[*1..3]-(s:contract_law_section)
        RETURN DISTINCT s.section_id AS section_id, s.title AS title, s.content AS content
        """

        result = self.execute_query(path_query, {"concept_name": concept_name})
        for record in result:
            section_id = record["section_id"]
            if section_id and section_id not in seen_section_ids:
                seen_section_ids.add(section_id)
                section = {
                    "section_id": section_id,
                    "title": record["title"] or "",
                    "content": record["content"] or ""
                }
                sections.append(section)

        return sections

    def calculate_statistics(self, data):
        """Calculate statistics about cases and sections per concept"""
        # Collect counts
        case_counts = []
        section_counts = []
        concept_stats = {}

        # For main concepts
        for concept in data["legalConcepts"]:
            name = concept["name"]
            case_count = len(concept.get("relatedCases", []))
            section_count = len(concept.get("relatedSections", []))

            case_counts.append(case_count)
            section_counts.append(section_count)

            concept_stats[name] = {
                "caseCount": case_count,
                "sectionCount": section_count
            }

            # For sub concepts
            for sub_concept in concept.get("subConcepts", []):
                sub_name = sub_concept["name"]
                sub_case_count = len(sub_concept.get("relatedCases", []))
                sub_section_count = len(sub_concept.get("relatedSections", []))

                case_counts.append(sub_case_count)
                section_counts.append(sub_section_count)

                concept_stats[sub_name] = {
                    "caseCount": sub_case_count,
                    "sectionCount": sub_section_count
                }

                # For sub-sub concepts
                for sub_sub_concept in sub_concept.get("subSubConcepts", []):
                    sub_sub_name = sub_sub_concept["name"]
                    sub_sub_case_count = len(sub_sub_concept.get("relatedCases", []))
                    sub_sub_section_count = len(sub_sub_concept.get("relatedSections", []))

                    case_counts.append(sub_sub_case_count)
                    section_counts.append(sub_sub_section_count)

                    concept_stats[sub_sub_name] = {
                        "caseCount": sub_sub_case_count,
                        "sectionCount": sub_sub_section_count
                    }

        # Calculate statistics
        stats = {
            "cases": {
                "total": sum(case_counts),
                "average": statistics.mean(case_counts) if case_counts else 0,
                "median": statistics.median(case_counts) if case_counts else 0,
                "max": max(case_counts) if case_counts else 0,
                "min": min(case_counts) if case_counts else 0,
                "conceptsWithCases": sum(1 for count in case_counts if count > 0),
                "conceptsWithoutCases": sum(1 for count in case_counts if count == 0)
            },
            "sections": {
                "total": sum(section_counts),
                "average": statistics.mean(section_counts) if section_counts else 0,
                "median": statistics.median(section_counts) if section_counts else 0,
                "max": max(section_counts) if section_counts else 0,
                "min": min(section_counts) if section_counts else 0,
                "conceptsWithSections": sum(1 for count in section_counts if count > 0),
                "conceptsWithoutSections": sum(1 for count in section_counts if count == 0)
            },
            "totalConcepts": len(case_counts),
            "conceptStats": concept_stats
        }

        # Find concepts with most cases and sections
        if case_counts:
            max_case_count = max(case_counts)
            concepts_with_most_cases = [name for name, stat in concept_stats.items() if
                                        stat["caseCount"] == max_case_count]
            stats["cases"]["conceptsWithMost"] = concepts_with_most_cases

        if section_counts:
            max_section_count = max(section_counts)
            concepts_with_most_sections = [name for name, stat in concept_stats.items() if
                                           stat["sectionCount"] == max_section_count]
            stats["sections"]["conceptsWithMost"] = concepts_with_most_sections

        return stats

    def extract_all_concepts_with_related_entities(self):
        """Extract all legal concepts with their related cases and sections"""
        # Connect to Neo4j
        self.connect()

        try:
            # First explore the database structure to help with debugging
            self.explore_database_structure()

            # Get concept hierarchy
            hierarchy = self.get_concept_hierarchy()

            # Get all concepts (including those not in the hierarchy)
            all_concepts = self.get_all_legal_concepts()

            # Final result structure
            result = {"legalConcepts": []}

            # Process main concepts first (those in the hierarchy)
            for main_name, main_data in hierarchy.items():
                main_concept = {
                    "name": main_name,
                    "subConcepts": [],
                    "relatedCases": self.get_related_cases_for_concept(main_name),
                    "relatedSections": self.get_related_sections_for_concept(main_name)
                }

                # Process sub concepts
                for sub_name, sub_data in main_data["subConcepts"].items():
                    sub_concept = {
                        "name": sub_name,
                        "subSubConcepts": [],
                        "relatedCases": self.get_related_cases_for_concept(sub_name),
                        "relatedSections": self.get_related_sections_for_concept(sub_name)
                    }

                    # Process sub-sub concepts
                    for subsub_name in sub_data["subSubConcepts"]:
                        subsub_concept = {
                            "name": subsub_name,
                            "relatedCases": self.get_related_cases_for_concept(subsub_name),
                            "relatedSections": self.get_related_sections_for_concept(subsub_name)
                        }
                        sub_concept["subSubConcepts"].append(subsub_concept)

                    main_concept["subConcepts"].append(sub_concept)

                result["legalConcepts"].append(main_concept)

            # Process remaining concepts (those not in the hierarchy)
            hierarchy_concepts = set(hierarchy.keys())
            for sub_data in hierarchy.values():
                for sub_name in sub_data["subConcepts"].keys():
                    hierarchy_concepts.add(sub_name)
                    for subsub_data in sub_data["subConcepts"].values():
                        for subsub_name in subsub_data["subSubConcepts"].keys():
                            hierarchy_concepts.add(subsub_name)

            for concept_name in all_concepts:
                if concept_name not in hierarchy_concepts:
                    standalone_concept = {
                        "name": concept_name,
                        "relatedCases": self.get_related_cases_for_concept(concept_name),
                        "relatedSections": self.get_related_sections_for_concept(concept_name)
                    }
                    result["legalConcepts"].append(standalone_concept)

            # Calculate statistics
            stats = self.calculate_statistics(result)
            result["statistics"] = stats

            logging.info(f"Extracted data for {len(result['legalConcepts'])} legal concepts")
            logging.info(f"Average cases per concept: {stats['cases']['average']:.2f}")
            logging.info(f"Average sections per concept: {stats['sections']['average']:.2f}")

            return result

        finally:
            # Close the Neo4j connection
            self.close()


def save_to_json(data, filename="legal_concepts_with_relations.json"):
    """Save the extracted data to a JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    logging.info(f"Data saved to {filename}")


def save_statistics_to_file(statistics, filename="concept_statistics.json"):
    """Save just the statistics to a separate file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(statistics, f, indent=2, ensure_ascii=False)
    logging.info(f"Statistics saved to {filename}")


if __name__ == "__main__":
    try:
        print("Extracting all legal concepts with related cases and sections...")
        extractor = Neo4jExtractor()
        data = extractor.extract_all_concepts_with_related_entities()

        # Extract statistics
        stats = data["statistics"]

        print(f"\n=== Extraction Statistics ===")
        print(f"Total concepts: {stats['totalConcepts']}")

        print(f"\nCase Statistics:")
        print(f"  Total cases: {stats['cases']['total']}")
        print(f"  Average cases per concept: {stats['cases']['average']:.2f}")
        print(f"  Median cases per concept: {stats['cases']['median']}")
        print(f"  Max cases per concept: {stats['cases']['max']}")
        print(f"  Min cases per concept: {stats['cases']['min']}")
        print(
            f"  Concepts with cases: {stats['cases']['conceptsWithCases']} ({stats['cases']['conceptsWithCases'] / stats['totalConcepts'] * 100:.1f}%)")
        print(
            f"  Concepts without cases: {stats['cases']['conceptsWithoutCases']} ({stats['cases']['conceptsWithoutCases'] / stats['totalConcepts'] * 100:.1f}%)")
        if "conceptsWithMost" in stats["cases"]:
            print(f"  Concepts with most cases ({stats['cases']['max']} cases each):")
            for concept in stats["cases"]["conceptsWithMost"][:5]:  # Show top 5
                print(f"    - {concept}")

        print(f"\nSection Statistics:")
        print(f"  Total sections: {stats['sections']['total']}")
        print(f"  Average sections per concept: {stats['sections']['average']:.2f}")
        print(f"  Median sections per concept: {stats['sections']['median']}")
        print(f"  Max sections per concept: {stats['sections']['max']}")
        print(f"  Min sections per concept: {stats['sections']['min']}")
        print(
            f"  Concepts with sections: {stats['sections']['conceptsWithSections']} ({stats['sections']['conceptsWithSections'] / stats['totalConcepts'] * 100:.1f}%)")
        print(
            f"  Concepts without sections: {stats['sections']['conceptsWithoutSections']} ({stats['sections']['conceptsWithoutSections'] / stats['totalConcepts'] * 100:.1f}%)")
        if "conceptsWithMost" in stats["sections"]:
            print(f"  Concepts with most sections ({stats['sections']['max']} sections each):")
            for concept in stats["sections"]["conceptsWithMost"][:5]:  # Show top 5
                print(f"    - {concept}")

        # Save data and statistics
        save_to_json(data)
        save_statistics_to_file(stats, "concept_statistics.json")

        print(f"\nData saved to legal_concepts_with_relations.json")
        print(f"Statistics saved to concept_statistics.json")

    except Exception as e:
        logging.error(f"Error during extraction: {str(e)}")
        print(f"Error: {str(e)}")