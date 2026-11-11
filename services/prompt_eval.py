# import standard libraries
import json
from statistics import mean
import ast
import re

# import third-party libraries

# import project modules
from services.chatbot import ChatSession
from services.chatbot import USER_ROLE
from services.chatbot import ASSISTANT_ROLE



def generate_dataset():
    prompt = """
    Generate an evaluation dataset for a prompt evaluation. The dataset will be used to evaluate prompts that generate Python, JSON, or Regex specifically for AWS-related tasks. Generate an array of JSON objects, each representing task that requires Python, JSON, or a Regex to complete.
    Return only a JSON array. Do not include any explanation, markdown, or text outside the JSON.
    Example output:

    [
    {
        "task": "Description of task",
        "format": "The format is one of three types: json, python, or regex.",
        "solution_criteria": "Key criteria used to judge whether the output correctly solves the task"
    },
    ...additional
    ]

    * Focus on tasks that can be solved by writing a single Python function, a single JSON object, or a single regex
    * Focus on tasks that do not require writing much code

    Please generate 3 objects.

    """
    session = ChatSession()
    session.add_message(USER_ROLE, prompt)
    #session.add_message(ASSISTANT_ROLE, "```json")
    #session.set_stop_sequences("```")
    return json.loads(session.chat())

def run_prompt(test_case):
    """Merges the prompt and test case input, then returns the result"""
    prompt = f"""
        Please solve the following task:
        {test_case["task"]}
        * Respond only with Python, JSON, or a plain Regex
        * Do not add any comments or commentary or explanation or markdown to the code
        """
    session = ChatSession()
    session.add_message(USER_ROLE, prompt)
    output = session.chat()
    return output

def run_test_case(test_case):
    """Calls run_prompt, then grades the result"""
    output = run_prompt(test_case)

    # Grading
    model_eval = grade_by_model(test_case, output)
    model_score = model_eval["score"]

    code_score = grade_by_code(test_case, output)

    score = (model_score + code_score) / 2 

    reasoning = model_eval["reasoning"]

    return {
        "output": output,
        "test_case": test_case,
        "score": score,
        "reasoning": reasoning
    }

def run_eval(dataset):
    """Loads the dataset and calls run test_case with each case"""
    results = []

    for test_case in dataset:
        result = run_test_case(test_case)
        results.append(result)

    avg_score = mean([result["score"] for result in results])

    print(f"Average score: {avg_score}")

    return results

def grade_by_model(test_case, output):
    # Create evaluation prompt
    eval_prompt = f"""
    You are an expert code reviewer. Evaluate this AI-generated solution.
    
    Task: {test_case["task"]}
    Solution: {output}
    Solution criteria: {test_case["solution_criteria"]}
    
    Provide your evaluation as a structured JSON object with:
    - "strengths": An array of 1-3 key strengths
    - "weaknesses": An array of 1-3 key areas for improvement  
    - "reasoning": A concise explanation of your assessment
    - "score": A number between 1-10
    """
    session = ChatSession()
    session.add_message(USER_ROLE, eval_prompt)
    session.set_system_prompt("Only return the result in JSON format and do not include any other descriptive text.")
    results = session.chat()
    return json.loads(results)

def grade_by_code(test_case, output):
    match test_case["format"]:
        case "json":
            return validate_json(output)
        case "python":
            return validate_python(output)
        case "regex":
            return validate_regex(output)

def validate_python(text):
    try:
        ast.parse(text.strip())
        return 10
    except SyntaxError:
        return 0

def validate_json(text):
    try:
        json.loads(text.strip())
        return 10
    except json.JSONDecodeError:
        return 0

def validate_regex(text):
    try:
        re.compile(text.strip())
        return 10
    except re.error:
        return 0

    
        