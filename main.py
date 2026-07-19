import sys
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from anthropic import Anthropic
from openai import OpenAI
from google import genai
from dotenv import load_dotenv
from tqdm import tqdm

load_dotenv()

def openai_response(user_prompt:str):
    client = OpenAI()
    # user_prompt = sys.argv[1]
    response = client.responses.create(
        model="gpt-4o-mini",
        input = user_prompt
    )

    return response.output_text


def google_response(user_prompt:str):
    client = genai.Client()
    interaction = client.interactions.create(
        model="gemini-3.5-flash",
        input = user_prompt
    )
    return interaction.output_text

def claude_response(user_prompt:str):
    client = Anthropic(
    # This is the default and can be omitted
    api_key=os.environ.get("ANTHROPIC_API_KEY"),
    )
    
    message = client.messages.create(
        max_tokens=1024,
        messages=[
        {
            "role": "user",
            "content": user_prompt,
        }
        ],
        model="claude-sonnet-5",
        )
    for block in message.content:
        if block.type == "text":
            return block.text


def final_improvement_response(openai_response:str, google_response:str, claude_response:str, question: str):
    client = Anthropic(
    api_key=os.environ.get("ANTHROPIC_API_KEY"),
    )
    
    message = client.messages.create(
        max_tokens=1024,
        messages=[
        {
            "role": "user",
            "content": f"""
            You are a expert Analyst in analyising the responses given to you. Your job is to select one of the three responses given to you based on the question. while selecting one input, you should fair and unbiased and make sure the answer is provided in context of the question- 
            
            Question :  {question},
            Response-1 : {openai_response}
            Response-2 : {google_response}
            Response-3 : {claude_response}
            """,
        }
        ],
        model="claude-sonnet-5",
        )
    for block in message.content:
        if block.type == "text":
            return block.text

def main():
    user_prompt = sys.argv[1]
    providers = {
        "openai": openai_response,
        "google": google_response,
        "claude": claude_response
    }

    results = {}
    with ThreadPoolExecutor(max_workers=len(providers)) as executor:
        futures = {executor.submit(fn, user_prompt): name for name, fn in providers.items()}
        for future in tqdm(as_completed(futures), total=len(futures), desc="Querying providers"):
            name = futures[future]
            try:
                results[name] = future.result()
            except Exception as exc:
                results[name] = f"ERROR: {exc}"

    for name, output in results.items():
        print(f"\n=== {name} ===")
        print(output)
        
    return results


if __name__ == "__main__":
    three_ops = main()
    print(three_ops)
    print("Printing the most consistent output")
    consistent_response = final_improvement_response(openai_response=three_ops.get('openai',''),
                                              google_response=three_ops.get('google',''),
                                              claude_response=three_ops.get('claude',''),
                                              question=sys.argv[1])
    print(consistent_response)
    
