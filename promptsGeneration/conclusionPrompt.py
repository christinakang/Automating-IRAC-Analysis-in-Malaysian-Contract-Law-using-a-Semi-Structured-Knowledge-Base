#exp1 :  sceanrio + main question
def generatePrompt_conclusion_1(scenario,mainquesiton):
    instruction = '''Instruction :{Given a legal scenario occurring in Malaysia and main questions,give a conclusion for the main question.
    \n In your response, please use a python list for the conclusion, the conclusion should be in one sentence \n } '''
    mainquesiton = f'''Main questions: {{{ mainquesiton}}}'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + " Response:"
    return prompt


# Genereate prompt for exp1
i = 0
conclusion_prompts_exp1 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_conclusion_1(scenario[i],mainquestion[i])
    conclusion_prompts_exp1.append(tmp_prompt)
    i +=1

#%%
#exp2 :  sceanrio + main question + self check
def generatePrompt_conclusion_2(scenario,mainquesiton):
    instruction = '''Instruction :{Given a legal scenario occurring in Malaysia and main questions,give a conclusion for the main question.
    \n In your response, please use a python list for the conclusion,the conclusion should be in one sentence. Please only output the most useful conclusion based on the scenario and main question.
      \n } '''
    mainquesiton = f'''Main questions: {{{ mainquesiton}}}'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + " Response:"
    return prompt


# Genereate prompt for exp1
i = 0
conclusion_prompts_exp2 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_conclusion_2(scenario[i],mainquestion[i])
    conclusion_prompts_exp2.append(tmp_prompt)
    i +=1

#%%
#exp3 :  sceanrio + main question + decompose question
def generatePrompt_conclusion_3(scenario,mainquesiton,decompose):
    instruction = '''Instruction :{Given a legal scenario occurring in Malaysia and main questions and decomposed questions, please give a conclusion for the main question.
    \n In your response, please use a python list for the conclusion,the conclusion should be in one sentence \n } '''
    mainquesiton = f'''Main questions: {{{mainquesiton}}}'''
    decompose = f'''Decompose questions: {{{decompose}}}'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + decompose +" Response:"
    return prompt

# Genereate prompt for exp3
i = 0
conclusion_prompts_exp3 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_conclusion_3(scenario[i],mainquestion[i],decompose_ground[i])
    conclusion_prompts_exp3.append(tmp_prompt)
    i +=1
#conclusion_prompts_exp3
#%%
#exp4 :  sceanrio + main question + analysis
def generatePrompt_conclusion_4(scenario,mainquesiton,analysis):
    instruction = '''Instruction :{Given a legal scenario occurring in Malaysia and main questions and analysis, please give a conclusion for the main question.
    \n In your response, please use a python list for the conclusion,the conclusion should be in one sentence \n } '''
    mainquesiton = f'''Main questions: {{{mainquesiton}}}'''
    analysis = f'''Anlysis: {{{analysis}}}'''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquesiton + analysis +" Response:"
    return prompt

# Genereate prompt for exp3
i = 0
conclusion_prompts_exp4 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_conclusion_4(scenario[i],mainquestion[i],analysis_ground[i])
    conclusion_prompts_exp4.append(tmp_prompt)
    i +=1
