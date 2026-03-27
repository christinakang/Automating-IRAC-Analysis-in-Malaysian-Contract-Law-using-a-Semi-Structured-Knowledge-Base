#exp1 :  sceanrio + main question
def generatePrompt_analysis_1(scenario,mainquesiton):
    instruction = '''Instruction :{Given a legal scenario and main questions,answer the main questions by generate the analysis step by step in a point form. The response of the answer should follow the example of the sample analysis.Please add on related sections and court cases with page number from Malaysia Contract law.\n  } '''
    mainquesiton = f'''Main questions: {{{ mainquesiton}}}'''
    sample = ''' Sample analysis :{(1) According to {Eckhardt Marine GmbH v Sheriff, High Court of Malaya, Seremban (2001) 4 MLJ 49[10]} THEN Alan's advertisement to sell the book for $1000 is an invitation to treat \n(2) IF Alan's advertisement to sell the book for $1000 is an invitation to treat THEN Cate's reply to buy the book for $ 1000 is an offer. {Section 4.1} \n '''
    instruction2 = ''' In your response, please use a python list for the analysis \n'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton +sample +instruction2+ " Response:"
    return prompt

# Genereate prompt for exp1
i = 0
analysis_prompts_exp1 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_analysis_1(scenario[i],mainquestion[i])
    analysis_prompts_exp1.append(tmp_prompt)
    i +=1

#%%
#exp2 :  sceanrio + main question + self check
def generatePrompt_analysis_2(scenario,mainquesiton):
    instruction = '''Instruction :{Given a legal scenario and main questions,answer the main questions by generate the analysis step by step in a point form. The response of the answer should follow the example of the sample analysis.Please add on related sections and court cases with page number from Malaysia Contract law.\n  } '''
    mainquesiton = f'''Main questions: {{{mainquesiton}}}'''
    sample = ''' Sample analysis :{(1) According to {Eckhardt Marine GmbH v Sheriff, High Court of Malaya, Seremban (2001) 4 MLJ 49[10]} THEN Alan's advertisement to sell the book for $1000 is an invitation to treat \n(2) IF Alan's advertisement to sell the book for $1000 is an invitation to treat THEN Cate's reply to buy the book for $ 1000 is an offer. {Section 4.1} \n '''
    instruction2 = '''Based on the main question and generated analysis, select the most relevant one to the given scneairo. In your response, please use a python list for the analysis \n'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + sample +instruction2 +" Response:"
    return prompt


# Genereate prompt for exp2
i = 0
analysis_prompts_exp2 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_analysis_2(scenario[i],mainquestion[i])
    analysis_prompts_exp2.append(tmp_prompt)
    i +=1

#%%
#exp3 :  sceanrio + main question + decompose questions
def generatePrompt_analysis_3(scenario,mainquesiton,decompose):
    instruction = '''Instruction :{Given a legal scenario and main questions,answer the main questions based on the decompose question and generate the analysis step by step in a point form. The response of the answer should follow the example of the sample analysis.Please add on related sections and court cases with page number from Malaysia Contract law.\n } '''
    mainquesiton = f'''Main questions: {{{mainquesiton}}}'''
    decompose = f'''Decompose questions: {{{decompose}}}'''
    sample = ''' Sample analysis :{(1) According to {Eckhardt Marine GmbH v Sheriff, High Court of Malaya, Seremban (2001) 4 MLJ 49[10]} THEN Alan's advertisement to sell the book for $1000 is an invitation to treat \n(2) IF Alan's advertisement to sell the book for $1000 is an invitation to treat THEN Cate's reply to buy the book for $ 1000 is an offer. {Section 4.1} \n '''
    instruction2 = ''' In your response, please use a python list for the analysis \n'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton +decompose + sample + instruction2+" Response:"
    return prompt

# Genereate prompt for exp3
i = 0
analysis_prompts_exp3 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_analysis_3(scenario[i],mainquestion[i],decompose_ground[i])
    analysis_prompts_exp3.append(tmp_prompt)
    i +=1

#%%
#exp4 :  sceanrio + main question + decompose questions + self check
def generatePrompt_analysis_4(scenario,mainquesiton,decompose):
    instruction = '''Instruction :{Given a legal scenario and main questions,answer the main questions based on the decompose question and generate the analysis step by step in a point form. The response of the answer should follow the example of the sample analysis.Please add on related sections and court cases with page number from Malaysia Contract law.    \n  }'''
    mainquesiton = f'''Main questions: {{{mainquesiton}}}'''
    decompose = f'''Decompose questions: {{{decompose}}}'''
    sample = ''' Sample analysis :{(1) According to {Eckhardt Marine GmbH v Sheriff, High Court of Malaya, Seremban (2001) 4 MLJ 49[10]} THEN Alan's advertisement to sell the book for $1000 is an invitation to treat \n(2) IF Alan's advertisement to sell the book for $1000 is an invitation to treat THEN Cate's reply to buy the book for $ 1000 is an offer. {Section 4.1} \n '''
    instruction2 = '''Based on the main question and generated analysis, select the most relevant one to the given scneairo. In your response, please use a python list for the analysis \n'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + decompose+ instruction2 + sample +" Response:"
    return prompt


# Genereate prompt for exp4
i = 0
analysis_prompts_exp4 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_analysis_4(scenario[i],mainquestion[i],decompose_ground[i])
    analysis_prompts_exp4.append(tmp_prompt)
    i +=1
