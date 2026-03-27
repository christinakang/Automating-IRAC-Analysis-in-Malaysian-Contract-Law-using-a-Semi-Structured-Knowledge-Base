# neo4jCreation — SKE Construction Scripts

This folder contains the scripts to build the **Semi-Structured Knowledge Base (SKE)** used in the LegalSemi paper. The SKE is stored as a Neo4j graph database.

## Citation

If you use these scripts or the resulting knowledge base in your research, please cite:

```bibtex
@article{kang2025legalsemi,
  title     = {Automating IRAC Analysis in Malaysian Contract Law using a Semi-Structured Knowledge Base},
  author    = {Kang, Xiaoxi and Qu, Lizhen and Soon, Lay-Ki and Li, Zhuang and Trakic, Adnan},
  journal   = {Artificial Intelligence and Law},
  publisher = {Springer},
  year      = {2025},
  doi       = {10.1007/s10506-025-09467-5}
}
```

> **Attribution & Copyright Notice**
> The SKE is constructed from content extracted from the textbook *"Law for Business"* (Trakic et al., 2022) and the *Contracts Act 1950*. The textbook content (interpretations, illustrations, legal concept hierarchy, and paragraph references stored in the Neo4j nodes) is **proprietary and protected by copyright**.
>
> If you use, reproduce, or build upon any content derived from the textbook, you MUST:
> 1. **Cite the original book:**
>    Trakic, A., Ramasamy, N., Sum, C. Y., Andrews, P. L., Murugan, S. B., Vijayganesh, P., & Chandran, K. (2022). *Law for Business*. Thomson Reuters.
> 2. **Purchase a legitimate copy** of the book. Do NOT reproduce the textbook content without authorisation from the publisher (Thomson Reuters).
>
> The statutory text from the *Contracts Act 1950* is public legislation of Malaysia.

## Scripts

| Script | Description |
|--------|-------------|
| `step1_createNeo4j_base_v2.py` | Creates base nodes (contract law sections, interpretations, legal concepts) and their relationships |
| `gerneateLegaalSemiRule.py` | Enriches court cases with LLM-generated facts and held details |
| `genreateLegalSemiConcept.py` | Extracts and attaches legal concepts to court cases via LLM |
| `steep5.2GenreateOtherCaseLegalSemi.py` | Merges enriched case data and legal concept nodes into Neo4j |
| `legalConept_extraction.py` | Queries Neo4j to export the full concept hierarchy with related cases and sections |
| `ruleRetreivalSample.py` | Sample script for retrieving rules by legal concept from the exported JSON |

## Running Order

```bash
# Step 1: Build the base graph (law sections, interpretations, legal concepts)
python step1_createNeo4j_base_v2.py

# Step 2: Enrich court cases with LLM-generated details
python gerneateLegaalSemiRule.py

# Step 3: Extract legal concepts for each case
python genreateLegalSemiConcept.py

# Step 4: Load enriched cases and concepts into Neo4j
python steep5.2GenreateOtherCaseLegalSemi.py

# Step 5: Export concept hierarchy with related entities
python legalConept_extraction.py
```

## Setup

Set the following environment variables in a `.env` file at the project root:

```
NEO4J_URI=neo4j://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

AZURE_OPENAI_API_KEY=your_key
AZURE_OPENAI_ENDPOINT=your_endpoint
```
