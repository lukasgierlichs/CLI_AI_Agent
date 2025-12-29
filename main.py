import os
import argparse
from dotenv import load_dotenv
from google import genai
from google.genai import types
from prompts import system_prompt
from call_function import available_functions, call_function

# Main function to run the Gemini content generation
def main():
    # Load environment variables from .env file
    load_dotenv()
    # Get the Gemini API key from environment variables
    api_key = os.environ.get("GEMINI_API_KEY")
    
    # Ensure the API key is available
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY environment variable not set.")
    
    # Initialize the Gemini client
    client = genai.Client(api_key=api_key)
    parser = argparse.ArgumentParser(description="Generate content using Gemini 2.5 Flash model.")
    parser.add_argument("user_prompt", type=str, help="The content prompt to generate from.")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    # Prepare the messages for content generation
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]
    if args.verbose:
        print(f"User prompt: {args.user_prompt}\n")
    
    generate_content(client, messages, args.verbose)

# Call the Gemini model to generate content
def generate_content(client, messages, verbose):
    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.5-flash", 
            contents=messages,
            config=types.GenerateContentConfig(
                tools=[available_functions],
                system_instruction=system_prompt,
            ),
        )
        # Extract usage metadata
        if not response.usage_metadata:
            raise RuntimeError("No usage metadata found in the response.")
        if verbose:
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        if not response.candidates:
            raise RuntimeError("No candidates returned from the model")
            
        for candidate in response.candidates:
            if candidate.content:    
                messages.append(candidate.content)
        
        if not response.function_calls:
            print(f"Final response:\n{response.text}")
            return
        function_responses = []
        for function_call in response.function_calls:
            result = call_function(function_call, verbose)
            if (
                not result.parts
                or not result.parts[0].function_response
                or not result.parts[0].function_response.response
            ):
                raise RuntimeError(f"Empty function response for {function_call.name}")
            if verbose:
                print(f"-> {result.parts[0].function_response.response}")
            function_responses.append(result.parts[0])
        messages.append(types.Content(
            role="user",
            parts=function_responses
        ))

    print("Reached maximum iteration limit without a final response.")
    raise SystemExit(1)
    
if __name__ == "__main__":
    main()
