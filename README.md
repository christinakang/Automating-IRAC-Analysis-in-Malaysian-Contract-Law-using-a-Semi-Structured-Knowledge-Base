# Automating IRAC Analysis in Malaysian Contract Law using a Semi-Structured Knowledge Base

[![Paper](https://img.shields.io/badge/Paper-Springer-blue)](https://doi.org/10.1007/s10506-025-09467-5)
[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-lightgrey.svg)](https://creativecommons.org/licenses/by/4.0/)

This repository contains the dataset and code for the paper:

> **Automating IRAC Analysis in Malaysian Contract Law using a Semi-Structured Knowledge Base**
> Xiaoxi Kang, Lizhen Qu, Lay-Ki Soon, Zhuang Li, Adnan Trakic
> *Artificial Intelligence and Law*, Springer, 2025
> https://doi.org/10.1007/s10506-025-09467-5

---

## Overview

This work introduces **LegalSemi**, a benchmark for automated legal reasoning based on the **IRAC** (Issue, Rule, Application, Conclusion) framework in Malaysian Contract Law. It is accompanied by a **Semi-structured Knowledge Base (SKE)** built from a law textbook, the Contracts Act 1950, and 76 court cases.

Key contributions:
- **54 legal scenarios** annotated with full IRAC analysis by law students and junior lawyers
- A **Semi-structured Knowledge Base (SKE)** with 3,207 nodes and 2,441 edges stored in Neo4j
- Experiments evaluating 4 LLMs (GPT-3.5 Turbo, Llama 2, Mistral, Gemini) on each IRAC stage
- SKE improves issue identification by **21.4%** and rule retrieval F1 by **17.2%**

---

## Repository Structure

```
.
├── legalsemi.json                  # Core LegalSemi dataset (54 scenarios with IRAC annotations)
├── legalsemi_details.json          # Extended dataset with enriched facts
├── processed_scenarios.json        # Pre-processed scenarios for retrieval experiments
├── legalConcept.csv                # Legal concept reference list
│
├── data/                           # Source data: textbook, court cases, Contract Act 1950
│   ├── contract_law.json           # Law textbook content
│   ├── court_case.json             # 76 court cases
│   ├── contractAct*.csv            # Contract Act sections and illustrations
│   ├── ano_scenarios.json          # Human-annotated scenarios
│   └── ...
│
├── neo4jCreation/                  # SKE construction (Neo4j knowledge graph)
│   ├── step1_createNeo4j_base_v2.py       # Create Neo4j nodes and relationships
│   ├── gerneateLegaalSemiRule.py          # Generate legal rules from case data
│   ├── genreateLegalSemiConcept.py        # Generate legal concepts
│   ├── legalConept_extraction.py          # Extract concepts via Neo4j queries
│   └── neo4jData/                         # Processed data for graph construction
│
├── promptsGeneration/              # Prompt generation for LLM experiments
│   ├── chatGPT.py                  # OpenAI API wrapper
│   ├── analysisPrompt.py           # Application stage prompts
│   ├── conclusionPrompt.py         # Conclusion stage prompts
│   ├── decomposePrompt.py          # Issue decomposition prompts
│   ├── evaluationPrompt.py         # Auto-evaluation prompts
│   ├── genreateLegalConceptPrompt.py      # Legal concept prompts
│   └── askCGemni.ipynb             # Gemini API experiments
│
├── ruleRAG_legalSemi/              # Rule retrieval experiments (Sec 4.4 of paper)
│   ├── genreateFact.py             # Generate enriched statute representations
│   ├── mergeJson.py                # Merge dataset files
│   ├── exp1_bm25_tfidf_legalSemmi/        # BM25 / TF-IDF on original text
│   ├── exp2_bm25_tfidf_legalSemi_expand/  # BM25 / TF-IDF on enriched text
│   ├── exp3_bm25_tfidf_legalSemi_legalConcept/  # Legal concept-based retrieval
│   └── exp4_embedding_legalConcept/       # Dense embedding retrieval
│
├── LLMResult/                      # LLM outputs for all 4 models
│   ├── gpt/                        # GPT-3.5 Turbo responses
│   ├── gemini/                     # Gemini responses
│   ├── llama/                      # Llama 2 70B responses
│   ├── mistral/                    # Mistral 7B responses
│   └── HumanEvaluation/            # Human evaluation annotations and results
│
├── resonse_eval_process/           # Auto-evaluation pipeline
│   └── eval_process.ipynb          # Evaluation notebook
│
└── resultAnalysis.ipynb            # Final result analysis and figures
```

---

## Dataset: LegalSemi

The core dataset (`legalsemi.json`) contains 54 legal scenarios from Malaysian Contract Law covering:

| Topic | Subtopics |
|-------|-----------|
| Offer and Acceptance | Proposal, invitation to treat, acceptance, revocation |
| Consideration | Types, adequacy, past consideration |
| Certainty | Vague terms, incomplete agreements |
| Capacity | Minors, mental disorder, intoxication |
| Intention | Commercial vs. domestic agreements |

Each scenario includes:
- The scenario text
- Main legal question
- **Issues** (decomposed sub-questions)
- **Rules** (statute sections and court cases from the Contracts Act 1950)
- **Application** (step-by-step reasoning with IF...THEN... structure)
- **Conclusion** (one-sentence answer)
- **Legal concepts** (from the SKE)

---

## Semi-Structured Knowledge Base (SKE)

> **Important — Attribution & Copyright Notice**
> The SKE is constructed from content extracted from the textbook *"Law for Business"* (Trakic et al., 2022) and the *Contracts Act 1950*. The textbook content (interpretations, illustrations, legal concept hierarchy, and paragraph references stored in the Neo4j nodes) is **proprietary and protected by copyright**.
>
> If you use, reproduce, or build upon any content derived from the textbook, you MUST:
> 1. **Cite the original book:**
>    Trakic, A., Ramasamy, N., Sum, C. Y., Andrews, P. L., Murugan, S. B., Vijayganesh, P., & Chandran, K. (2022). *Law for Business*. Thomson Reuters.
> 2. **Purchase a legitimate copy** of the book. Do NOT reproduce the textbook content without authorisation from the publisher (Thomson Reuters).
>
> The statutory text from the *Contracts Act 1950* is public legislation of Malaysia.

The SKE is stored in **Neo4j** and comprises:

| Node Type | Count | Description |
|-----------|-------|-------------|
| Contract law section | 304 | Sections from Contracts Act 1950 |
| Interpretation | 1,623 | Lay-language explanations from textbook |
| Extend content | 307 | Footnotes and case extensions |
| OtherCase | 59 | Court cases with legal context |
| Legal Concepts | 450 | Hierarchical legal concepts |

| Relationship Type | Count |
|-------------------|-------|
| CASE_CONCEPT_OF | 627 |
| CONCEPT_OF_INTERPRETATION | 384 |
| ADDITIONAL_INFO_OF | 307 |
| MENTIONS_SECTION | 222 |
| SUB_CONCEPT_OF / SUB_SUB_CONCEPT_OF | 293 |

---

## Setup

### 1. Install dependencies

```bash
pip install openai neo4j pandas scikit-learn sentence-transformers faiss-cpu google-generativeai
```

### 2. Configure environment variables

Copy the template and fill in your credentials:

```bash
cp ruleRAG_legalSemi/.env.example ruleRAG_legalSemi/.env
```

Required variables:
```
NEO4J_URI=neo4j://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password

OPENAI_API_KEY=your_openai_key
GEMINI_API_KEY=your_gemini_key
AZURE_OPENAI_KEY=your_azure_key        # optional
AZURE_OPENAI_ENDPOINT=your_endpoint    # optional
```

### 3. Set up Neo4j

Install [Neo4j Desktop](https://neo4j.com/download/) or use [Neo4j Aura](https://neo4j.com/cloud/platform/aura-graph-database/), then run:

```bash
python neo4jCreation/step1_createNeo4j_base_v2.py
python neo4jCreation/gerneateLegaalSemiRule.py
python neo4jCreation/genreateLegalSemiConcept.py
```

---

## Running the Experiments

### Legal Concept Identification (Sec 4.2)

```bash
cd promptsGeneration
python genreateLegalConceptPrompt.py   # generate prompts
# then run the corresponding notebook: askChatGPT_legalConcept_decomQ.ipynb
```

### Issue Identification (Sec 4.3)

```bash
python promptsGeneration/decomposePrompt.py
# notebooks: promptsGeneration/askChatGPT_analysis.ipynb
```

### Rule Retrieval (Sec 4.4)

```bash
# Experiment 1: BM25 / TF-IDF on original statute text
cd ruleRAG_legalSemi/exp1_bm25_tfidf_legalSemmi
python base_case_section_retreival.py

# Experiment 2: BM25 / TF-IDF on enriched text (illustrations + examples)
cd ../exp2_bm25_tfidf_legalSemi_expand
python base_case_sectionill_retreiveal.py

# Experiment 3: Legal concept-based retrieval
cd ../exp3_bm25_tfidf_legalSemi_legalConcept
python predict_legalConcept.py

# Experiment 4: Dense embedding retrieval
cd ../exp4_embedding_legalConcept
python predict_legalConcept.py
```

### Application & Conclusion Generation (Sec 4.5–4.6)

```bash
python promptsGeneration/analysisPrompt.py
python promptsGeneration/conclusionPrompt.py
# notebooks: promptsGeneration/askChatGPT_analysis.ipynb
#            promptsGeneration/askChatGPT3_conclusion.ipynb
```

### Result Analysis

Open `resultAnalysis.ipynb` or `ruleRAG_legalSemi/resultAnalysis.ipynb` to reproduce the figures and tables from the paper.

---

## Results Summary

### Issue Identification (F1 improvement with SKE legal concepts)

| Model | Without Concepts | With Concepts | Improvement |
|-------|-----------------|---------------|-------------|
| GPT-3.5 Turbo | ~0.55 | ~0.83 | +28.0% |
| Gemini | ~0.38 | ~0.60 | +21.4% |
| Llama 2 | ~0.22 | ~0.30 | +8.0% |
| Mistral | ~0.10 | ~0.43 | +33.0% |

### Rule Retrieval (Smooth TF-IDF, enriched index)

| Task | Precision@10 | Recall@20 |
|------|-------------|-----------|
| Statute retrieval | 14.94% | 60.72% |
| Case retrieval | 20.90% | 30.94% |

---

## Citation

If you use LegalSemi in your research, please cite:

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

---

## License

This work is licensed under a [Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).

## Acknowledgements

This research is supported by the Monash PhD Global Mobility Program and the Malaysian Fundamental Research Grant Scheme (FRGS) FRGS/1/2022/ICT02/MUSM/02/2.
