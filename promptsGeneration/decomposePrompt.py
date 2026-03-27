#decompose exp 1: sceanrio + main question
def generatePrompt_decom_1(scenario,mainquestion):
    instruction = ''' Instruction :{Given a legal scenario in Malaysia, generate the decompose questions step by step. Be sure it is reasonable to answer the main question. }\n'''
    mainquestion = f'''\nMain questions: {{{mainquestion}}}\n'''
    instruction2 = '''In your response,please use a python list for all decomposed questions and sub questions.  '''
    prompt = instruction + "Scenario :{"+ scenario +"}"+ mainquestion + instruction2 +" \nResponse:"
    return prompt

# Genereate prompt for exp1 :  scenario + main question
i = 0
decomq_prompts_exp1 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_decom_1(scenario[i],mainquestion[i])
    decomq_prompts_exp1.append(tmp_prompt)
    i +=1



#exp 2: scenario + main question + self check
def generatePrompt_decom_2(scenario,mainquestion):
    instruction = '''Instruction :{Given a legal scenario in Malaysia, generate the decompose questions step by step. Be sure it is reasonable to answer the main question . \n }'''
    mainquestion = f'''Main questions: {{{mainquestion}}}'''
    instruction2 = '''In your response,please use a python list for all decomposed questions and sub questions.  '''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquestion + instruction2 +" Response:"
    return prompt

# Genereate prompt for exp2 :  scenario + main question+ self check
i = 0
decomq_prompts_exp2 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_decom_2(scenario[i],mainquestion[i])
    decomq_prompts_exp2.append(tmp_prompt)
    i +=1



#exp 3: scenario + main question + legal concept
def generatePrompt_decom_3(scenario,mainquestion,legalConcept):
    instruction = '''Instruction :{Given a legal scenario in Malaysia, generate the decomposed questions step by step based on the hint of the legal concepts. Be sure it is reasonable to answer the main question .  \n} '''
    mainquestion = f'''Main questions: {{{mainquestion}}}'''
    legalConcept = f'''Legal concepts: {{{legalConcept}}}'''
    instruction2 = '''In your response,please use a python list for all decomposed questions and sub questions.  '''
    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquestion +legalConcept + instruction2+" Response:"
    return prompt

# Genereate prompt for exp3 :  scenario + main question+ legal concept
i = 0
decomq_prompts_exp3 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_decom_3(scenario[i],mainquestion[i],legalConcept_ground[i])
    decomq_prompts_exp3.append(tmp_prompt)
    i +=1


#exp 4: scenario + main question + legal concept +self check
def generatePrompt_decom_4(scenario,mainquestion,legalConcept):
    instruction = '''Instruction :{Given a legal scenario in Malaysia, generate the decomposed questions step by step based on the hint of the legal concepts. Be sure it is reasonable to answer the main question . \n} '''
    mainquestion = f'''Main questions: {{{mainquestion}}}'''
    instruction2 = '''In your response,please use a python list for all decomposed questions and sub questions.  '''
    legalConcept = f'''Legal concepts: {{{legalConcept}}}'''

    prompt = instruction + "scenario :{"+ scenario +"}"+ mainquestion +legalConcept + instruction2 +" Response:"
    return prompt


# Genereate prompt for exp4
i = 0
decomq_prompts_exp4 = []

while i < len(scenario):
    #print(scenario[i])
    #print(mainquestion[i])
    tmp_prompt = generatePrompt_decom_4(scenario[i],mainquestion[i],legalConcept_ground[i])
    decomq_prompts_exp4.append(tmp_prompt)
    i +=1