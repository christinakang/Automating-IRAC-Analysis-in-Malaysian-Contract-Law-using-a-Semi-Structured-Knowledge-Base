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
import pandas as pd
import re
import logging
from nltk.tokenize import sent_tokenize
from neo4j import GraphDatabase
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# Add this at the beginning of your script, after imports
os.chdir(os.path.dirname(os.path.abspath(__file__)))


# Set up logging to file and console
log_file_path = '../logs/neo4j_creation.log'
os.makedirs(os.path.dirname(log_file_path), exist_ok=True)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_file_path),
        logging.StreamHandler()
    ]
)

class Neo4jHandler:
    def __init__(self, uri, username, password):
        self.driver = GraphDatabase.driver(uri, auth=(username, password))
        self.driver.verify_connectivity()

    def close(self):
        self.driver.close()

    def run_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return result.single()

    def execute_query(self, query, parameters=None):
        with self.driver.session() as session:
            result = session.run(query, parameters or {})
            return result.consume()

    def clear_database(self):
        with self.driver.session() as session:
            query = "MATCH (n) DETACH DELETE n"
            session.run(query)
            logging.info("Database cleared.")

    def read_nodes(self, node_name):
        nodes = []
        with self.driver.session() as session:
            query = f"MATCH (n:{node_name}) RETURN n"
            result = session.run(query)
            for record in result:
                node = record['n']
                nodes.append(node)
        return nodes

def create_law_nodes(driver, df_law):
    for section_id in df_law['section_id'].unique():
        filtered_df = df_law[df_law['section_id'] == section_id]
        for _, row in filtered_df.iterrows():
            parameters = {
                'section_id': row['section_id'],
                'section_content': row['content'],
                'section_title': row['title'],
                'section_chapter_title': row['Part title'],
                'illustration': row['illustration'],
                'example': row['example']
            }
            summary = driver.execute_query(
                """
                MERGE (section:contract_law_section {
                  section_id: $section_id, 
                  content: $section_content, 
                  title: $section_title, 
                  chapter_title: $section_chapter_title,
                  illustration: $illustration,
                  example: $example
                })
                MERGE (chapterConcept:legalConcepts {name: $section_chapter_title})
                MERGE (titleConcept:legalConcepts {name: $section_title})
                MERGE (section)-[:HAS_CHAPTER]->(chapterConcept)
                MERGE (section)-[:HAS_TITLE]->(titleConcept)
                """, parameters)

            logging.info(f"Created section node: {row['section_id']} with title '{row['title']}' "
                         f"and chapter '{row['Part title']}'")

class DataProcessor:
    @staticmethod
    def check_id(string):
        pattern = r'^P\d{1,2}-\d{3}$'
        return re.search(pattern, string) is not None

    @staticmethod
    def clean_content(paragraph):
        if paragraph is None:
            return None
        cleaned_paragraph = re.sub(r'\d+\n', '', paragraph)
        cleaned_paragraph = re.sub(r'\n', ' ', cleaned_paragraph)
        return cleaned_paragraph

    @staticmethod
    def get_section_entity(content):
        if not isinstance(content, str):
            return None
        sentences = sent_tokenize(content.lower())
        formatted_sections = set()
        for sentence in sentences:
            if 'section' in sentence and 'contracts act 1950' in sentence:
                section_numbers = re.findall(r"section\s*(\d+)(?:\((\d+)\))?", sentence)
                for section in section_numbers:
                    if section[1]:
                        formatted_sections.add(f"{section[0]}.{section[1]}")
                    else:
                        formatted_sections.add(section[0])
        return sorted(formatted_sections) if formatted_sections else None

    @staticmethod
    def convert_number(number):
        number = str(number).replace('[', '').replace(']', '').replace(':', '').replace('-', '')
        integer_part, decimal_part = number.split('.')
        decimal_part = decimal_part.ljust(3, '0')
        return f'P{integer_part.strip()}-{decimal_part.strip()}'

    @staticmethod
    def convert_to_concept_format(concept):
        # This method ensures consistent formatting for concept names
        return concept.strip().lower() if isinstance(concept, str) else None

def create_interpretation_nodes(driver, df_interpretation):
    for _, row in df_interpretation.iterrows():
        p_id = row['id']
        p_content = row['content']
        p_extract = row.get('extract')
        if p_extract:
            p_content += f" Extract: {p_extract}"
        p_content = DataProcessor.clean_content(p_content)
        p_boxg = DataProcessor.clean_content(row.get('boxg'))

        # Merge Interpretation and Extend_content nodes
        if DataProcessor.check_id(p_id):
            if p_boxg:
                parameters = {'p_id': p_id, 'p_content': p_content, 'p_boxg': p_boxg}
                query = """
                MERGE (interpretation:Interpretation {para_id: $p_id, p_content: $p_content})
                MERGE (extend_content:Extend_content {para_id: $p_id, extend_content: $p_boxg})
                MERGE (extend_content)-[:ADDITIONAL_INFO_OF]->(interpretation)
                """
            else:
                parameters = {'p_id': p_id, 'p_content': p_content}
                query = """
                MERGE (interpretation:Interpretation {para_id: $p_id, p_content: $p_content})
                """
            driver.execute_query(query, parameters)
            logging.info(f"Created interpretation node: {p_id}")

            # Identify contract law sections in combined content
            combined_content = f"{p_content} {p_boxg}" if p_boxg else p_content
            sections = DataProcessor.get_section_entity(combined_content)
            if sections:
                for section in sections:
                    merge_relationship(driver, p_id, section)


def merge_relationship(driver, para_id, section_id):
    parameters = {'para_id': para_id, 'section_id': section_id}

    # Check if both nodes exist
    check_query = """
    MATCH (i:Interpretation {para_id: $para_id})
    MATCH (s:contract_law_section {section_id: $section_id})
    RETURN i, s
    """
    result = driver.run_query(check_query, parameters)

    # If both nodes exist, create the relationship
    if result and result['i'] and result['s']:
        driver.execute_query(
            """
            MATCH (i:Interpretation {para_id: $para_id})
            MATCH (s:contract_law_section {section_id: $section_id})
            MERGE (i)-[:MENTIONS_SECTION]->(s)
            """, parameters
        )
        logging.info(f"Merged relationship between interpretation {para_id} and section {section_id}")
    else:
        logging.warning(
            f"Either Interpretation {para_id} or Section {section_id} does not exist. Relationship not created.")


def create_legal_concept(driver, df_index_page):
    for _, row in df_index_page.iterrows():
        main_concept = DataProcessor.convert_to_concept_format(row['primaryie_text'])
        sub_concept = DataProcessor.convert_to_concept_format(row['secondaryies_text'])
        sub_sub_concept = DataProcessor.convert_to_concept_format(row['tertiaryies_text']) if pd.notna(
            row['tertiaryies_text']) else None
        para_ids = row['page_nums_converted'].split(',')

        for para_id in para_ids:
            convert_id = DataProcessor.convert_number(para_id)
            if sub_sub_concept and str(sub_sub_concept).lower() != 'nan':
                create_full_concept_hierarchy(driver, main_concept, sub_concept, sub_sub_concept, convert_id)
            else:
                create_main_and_sub_concept(driver, main_concept, sub_concept, convert_id)


def create_main_and_sub_concept(driver, main_concept, sub_concept, para_id):
    parameters = {
        'main_concept': main_concept,
        'sub_concept': sub_concept,
        'para_id': para_id
    }
    driver.execute_query(
        """
        MERGE (main:legalConcepts {name: $main_concept})
        MERGE (sub:legalConcepts {name: $sub_concept})
        MERGE (sub)-[:SUB_CONCEPT_OF]->(main)
        WITH main, sub
        MATCH (i:Interpretation {para_id: $para_id})
        MERGE (main)-[:CONCEPT_OF_INTERPRETATION]->(i)
        """, parameters
    )
    logging.info(f"Created legal concept: main={main_concept}, sub={sub_concept}, linked to interpretation {para_id}")


def create_full_concept_hierarchy(driver, main_concept, sub_concept, sub_sub_concept, para_id):
    parameters = {
        'main_concept': main_concept,
        'sub_concept': sub_concept,
        'sub_sub_concept': sub_sub_concept,
        'para_id': para_id
    }
    driver.execute_query(
        """
        MERGE (main:legalConcepts {name: $main_concept})
        MERGE (sub:legalConcepts {name: $sub_concept})
        MERGE (sub_sub:legalConcepts {name: $sub_sub_concept})
        MERGE (sub)-[:SUB_CONCEPT_OF]->(main)
        MERGE (sub_sub)-[:SUB_SUB_CONCEPT_OF]->(sub)
        WITH main
        MATCH (i:Interpretation {para_id: $para_id})
        MERGE (main)-[:CONCEPT_OF_INTERPRETATION]->(i)
        """, parameters
    )
    logging.info(
        f"Created full legal concept hierarchy: main={main_concept}, sub={sub_concept}, sub_sub={sub_sub_concept}, linked to interpretation {para_id}")


def main():
    URI = os.getenv("NEO4J_URI")
    USERNAME = os.getenv("NEO4J_USERNAME")
    PASSWORD = os.getenv("NEO4J_PASSWORD")

    driver = Neo4jHandler(URI, USERNAME, PASSWORD)

    # Clear the database
    driver.clear_database()

    # Load law nodes
    with open('neo4jData/df_law_illu_gpt_response_processed.json', 'r', encoding='utf-8') as file:
        data = json.load(file)
    df_law = pd.DataFrame.from_dict(data)
    create_law_nodes(driver, df_law)

    # Load and create interpretation nodes
    with open('neo4jData/updated_bookContent.json', 'r', encoding='utf-8') as file:
        interpretation_data = json.load(file)
    df_interpretation = pd.DataFrame(interpretation_data)
    create_interpretation_nodes(driver, df_interpretation)

    # Create legal concepts
    df_index_page = pd.read_csv('neo4jData/all_index_filtered_df.csv')
    create_legal_concept(driver, df_index_page)



    # Count nodes and relationships
    query_count_nodes = "MATCH (n) RETURN count(n) AS nodeCount"
    query_count_edges = "MATCH ()-[r]->() RETURN count(r) AS edgeCount"

    node_count = driver.run_query(query_count_nodes)['nodeCount']
    edge_count = driver.run_query(query_count_edges)['edgeCount']

    # Log and display counts
    logging.info(f"Number of nodes: {node_count}")
    logging.info(f"Number of edges: {edge_count}")
    print("Number of nodes:", node_count)
    print("Number of edges:", edge_count)

    driver.close()

if __name__ == "__main__":
    main()
