import os
from dotenv import load_dotenv
from google import genai
import argparse
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function
import time


load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")
if(api_key == None):
    raise RuntimeError("GEMINI_API_KEY not found in environment variables. Please set it in the .env file.")
client = genai.Client(api_key=api_key)

parser = argparse.ArgumentParser(description="Chatbot")
parser.add_argument("user_prompt", type=str, help="User prompt")
parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
args = parser.parse_args()

messages: list[types.Content] = [
    types.Content(role="user", parts=[types.Part(text=args.user_prompt)])
]
user_prompt = args.user_prompt

for _ in range(20):
    
    response = client.models.generate_content(
        model="gemini-2.5-flash", 
        contents=messages,
        config=types.GenerateContentConfig(
            tools=[available_functions],
            system_instruction=system_prompt,
        ),
    )

    if(len(response.candidates) > 0):
        for candidate in response.candidates:
            messages.append(candidate.content)

    if(args.verbose):
        print(f"User prompt: {user_prompt}")
        print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}\nResponse tokens: {response.usage_metadata.candidates_token_count}")

    if(response.usage_metadata == None):
        raise RuntimeError("Usage metadata is None. Likely indicates a failed API request.")

    if(response.function_calls != None and len(response.function_calls) > 0):
        function_results = []
        for function_call in response.function_calls:
            print(f"Calling function: {function_call.name}({function_call.args})")
            function_call_result = call_function(function_call, verbose=args.verbose)
            if(len(function_call_result.parts) == 0):
                raise Exception("Function call result has no parts.")
            if(function_call_result.parts[0].function_response == None):
                raise Exception("Function call result part has no function response.")
            if(function_call_result.parts[0].function_response.response == None):
                raise Exception("Function call result part has no function response.")
            function_results.append(function_call_result.parts[0])
            if(args.verbose):
                print(f"-> {function_call_result.parts[0].function_response.response}")
        
        messages.append(types.Content(role="user", parts=function_results))
        if(_ == 19):
            print("Reached maximum iterations. Ending conversation.")
            exit(1)
    else:
        print(f"Response:\n{response.text}")
        break
    
    #wait a few seconds before making the next API call to avoid rate limits
    time.sleep(2)



