# generate prompt for evaluation the legal concept
def eval_legalConcept(legalConcept,legalConceptG):
    instruction = '''Instruction :{You are a legal professional, Please compare the provided legal concepts with the ground truth legal concepts and represent the evaluation results using a Python list. \n'''
    legalConcept = f'''Legal Concept : \n {{{legalConcept}}}'''
    legalConceptG = f'''Ground Truth Concepts:  {{{legalConceptG}}}'''
    instruction2 = '''  Evaluation Criteria: : \n
    1: Strongly agree - The concept accurately matches the ground truth elements, citing relevant legal precedents or sources.\n
    0: Neutral - The concept is mentioned but lacks direct alignment or references to the ground truth.\n
    -1: Disagree - The concept is inaccurately identified or not relevant to the ground truth elements.\n

    Please use a Python list to indicate the evaluation score for each legal concept compared to the ground truth. For instance, if the concept matches perfectly, assign a score of 1. If it doesn't align, assign a score of -1, and if it's somewhat related but lacks specific relevance, assign a score of 0.\n
     '''
    prompt = instruction +  legalConcept + instruction2 + legalConceptG + "Response:"
    return prompt

# Replace 'file_path.csv' with the path to your CSV file
file_path = 'legalconcept_prompts_response.csv'


# generate prompt for evaluation the decompose questions
def eval_decomq(decomposeQ,decomposeQG):
    instruction = '''Instruction :{You are a legal professional, Evaluate the provided decomposed questions in comparison to the ground truth based on the evaluation criteria. Assign scores to each decomposed question indicating its relevance and alignment with the corresponding ground truth question. \n'''
    decomposeQ = f'''Decompose question : \n {{{decomposeQ}}}'''
    decomposeQG = f'''Ground Truth:  {{{decomposeQG}}}'''
    instruction2 = '''  Evaluation Criteria: : \n
   Do you agree that the issues (issue and decomposed questions) are Clarity and completeness of the issues and sub-issues.Relevance of the identified issues to the problem at hand. Appropriateness of the decomposition of complex questions.\n
    1: Strongly agree - The issue and sub-issues listed in the document are clear, comprehensive, and highly relevant to the problem.\n
    0: Neutral - The issues are identified but may require further clarification or additional depth.\n
    -1: Disagree - The issues are unclear, incomplete, or not directly related to the problem according to the document.\n

    Please use a Python list program to indicate the evaluation score for each legal concept compared to the ground truth. For instance, if the concept matches perfectly, assign a score of 1. If it doesn't align, assign a score of -1, and if it's somewhat related but lacks specific relevance, assign a score of 0. You only need to show the evalaution result based on this criteria in python list.\n
     '''
    prompt = instruction +  decomposeQ + instruction2 + decomposeQG + "Response:"
    return prompt

# Replace 'file_path.csv' with the path to your CSV file
file_path = 'decom_prompts_response.csv'

# Read the CSV file into a Pandas DataFrame
decom_prompts_response = pd.read_csv(file_path)

decom_prompts_response

# generate prompt for evaluation the analysis
def eval_analysis(analysis,analysisG):
    instruction = '''Instruction :{You are a legal professional, Evaluate the provided analysis in comparison to the ground truth based on the evaluation criteria. Assign scores for the analysis and alignment with the corresponding ground truth analysis. \n'''
    analysis = f'''Analysis : \n {{{analysis}}}'''
    analysisG = f'''Ground Truth:  {{{analysisG}}}'''
    instruction2 = '''  Evaluation Criteria: : \n
   Do you agree that the analysis are Thorough examination of the facts and application of the law to the facts.Consideration of counterarguments or alternative interpretations. Transparency regarding any assumptions made during the analysis.\n
    1: Strongly agree - The document's analysis is logically structured and coherent, comprehensive, and makes reasonable assumptions. It addresses counterarguments and alternative interpretations.\n
    0: Neutral - The analysis is logically structured but may lack comprehensiveness or may have some minor logical flaws according to the document.\n
    -1: Disagree - The analysis lacks clear logical structure, comprehensiveness, or contains major logical flaws as indicated in the document.\n


    Please use a Python list program to indicate the evaluation score for the analysis compared to the ground truth. For instance, if the analysis matches perfectly, assign a score of 1. If it doesn't align, assign a score of -1, and if it's somewhat related but lacks specific relevance, assign a score of 0. You only need to show the evalaution result based on this criteria in python list.\n
     '''
    prompt = instruction +  analysis + instruction2 + analysisG + "Response:"
    return prompt

# Replace 'file_path.csv' with the path to your CSV file
file_path = 'analysis_prompts_response.csv'

# Read the CSV file into a Pandas DataFrame
analysis_prompts_response = pd.read_csv(file_path)


analysis_exp1_response = analysis_prompts_response['exp1_response']
analysis_exp2_response = analysis_prompts_response['exp2_response']
analysis_exp3_response = analysis_prompts_response['exp3_response']
analysis_exp4_response = analysis_prompts_response['exp4_response']

i = 0
analysis_exp1_response_evaluation_prompt =[]
analysis_exp2_response_evaluation_prompt =[]
analysis_exp3_response_evaluation_prompt =[]
analysis_exp4_response_evaluation_prompt =[]
while i < len(scenario):
    tmp_prompt = eval_analysis(analysis_exp1_response[i],analysis_ground[i])
    #print(tmp_prompt)
    analysis_exp1_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_analysis(analysis_exp2_response[i],analysis_ground[i])
    #print(tmp_prompt)
    analysis_exp2_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_analysis(analysis_exp3_response[i],analysis_ground[i])
    #print(tmp_prompt)
    analysis_exp3_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_analysis(analysis_exp4_response[i],analysis_ground[i])
    analysis_exp4_response_evaluation_prompt.append(tmp_prompt)
    i +=1
df_analysis_prompt_evaluation = pd.DataFrame({
    'exp1': analysis_exp1_response_evaluation_prompt,
    'exp2': analysis_exp2_response_evaluation_prompt,
    'exp3': analysis_exp3_response_evaluation_prompt,
    'exp4': analysis_exp4_response_evaluation_prompt
})
df_analysis_prompt_evaluation.to_csv("analysis_prompts_evaluation.csv")
df_analysis_prompt_evaluation['exp1'][1]


# generate prompt for evaluation the conclusion
def eval_conclusion(conclusion, conclusionG):
    instruction = '''Instruction :{You are a legal professional, Evaluate the provided conclusion with the ground truth based on the evaluation criteria.  \n'''
    conclusion = f'''Conclusion : \n {{{conclusion}}}'''
    conclusionG = f'''Ground Truth:  {{{conclusionG}}}'''
    instruction2 = '''  Evaluation Criteria: : \n
   Do you agree that the conclusion is Clarity and conciseness of the conclusion. Alignment of the conclusion with the analysis and legal concepts.\n
    1: Strongly agree - The document's conclusion is clear, concise, and aligns well with the analysis and legal concepts, addressing any unresolved issues or uncertainties.\n
    0: Neutral - The conclusion is present but may need more clarity, conciseness, or better alignment with the analysis as per the document.\n
    -1: Disagree - The conclusion lacks clarity, conciseness, or alignment with the analysis according to the document.\n

    Please use a Python list to indicate the evaluation score for the conclusion compared to the ground truth. For instance, if the conclusion matches perfectly, assign a score of 1. If it doesn't align, assign a score of -1, and if it's somewhat related but lacks specific relevance, assign a score of 0. You only need to show the evalaution result based on this criteria in python list.\n
     '''
    prompt = instruction + conclusion + instruction2 + conclusionG + "Response:"
    return prompt


# Replace 'file_path.csv' with the path to your CSV file
file_path = 'conclusion_prompts_response.csv'

# Read the CSV file into a Pandas DataFrame
conclusion_prompts_response = pd.read_csv(file_path)

conclusion_exp1_response = conclusion_prompts_response['exp1_response']
conclusion_exp2_response = conclusion_prompts_response['exp2_response']
conclusion_exp3_response = conclusion_prompts_response['exp3_response']
conclusion_exp4_response = conclusion_prompts_response['exp4_response']

i = 0
conclusion_exp1_response_evaluation_prompt = []
conclusion_exp2_response_evaluation_prompt = []
conclusion_exp3_response_evaluation_prompt = []
conclusion_exp4_response_evaluation_prompt = []
while i < len(scenario):
    tmp_prompt = eval_conclusion(conclusion_exp1_response[i], conclusion_ground[i])
    # print(tmp_prompt)
    conclusion_exp1_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_conclusion(conclusion_exp2_response[i], conclusion_ground[i])
    # print(tmp_prompt)
    conclusion_exp2_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_conclusion(conclusion_exp3_response[i], conclusion_ground[i])
    # print(tmp_prompt)
    conclusion_exp3_response_evaluation_prompt.append(tmp_prompt)
    tmp_prompt = eval_conclusion(conclusion_exp4_response[i], conclusion_ground[i])
    conclusion_exp4_response_evaluation_prompt.append(tmp_prompt)
    i += 1

df_conclusion_prompt_evaluation = pd.DataFrame({
    'exp1': conclusion_exp1_response_evaluation_prompt,
    'exp2': conclusion_exp2_response_evaluation_prompt,
    'exp3': conclusion_exp3_response_evaluation_prompt,
    'exp4': conclusion_exp4_response_evaluation_prompt
})
df_conclusion_prompt_evaluation.to_csv("conclusion_prompts_evaluation.csv")

