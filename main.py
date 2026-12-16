from logging import exception
import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function
import json
load_dotenv()

def main():

	parser = argparse.ArgumentParser(description="Baby Agent")
	parser.add_argument("user_prompt", type=str, help="The prompt for the AI")
	parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
	args = parser.parse_args()


	api_key = os.environ.get("OPENROUTER_API_KEY")

	if api_key is None:
		raise Exception("OPENROUTER_API_KEY environment variable is not set.")

	# USE OPENAI CLIENT WITH OPENROUTER ENDPOINT
	#client = OpenAI(
	#    base_url="https://openrouter.ai/api/v1",
	#    api_key=api_key,
	#)

	client = OpenAI(
		base_url="http://127.0.0.1:5001/v1",
		api_key="not-needed",
		
	)

	messages=[
		{
			"role": "system",
			"content": system_prompt,
		},
		{
			"role": "user",
			"content": args.user_prompt,
		}
	]


	for counter in range(20):
		# call the model, handle responses, etc.

		response = client.chat.completions.create(
		model="openrouter/free",
		messages=messages,
		tools=available_functions,
		)

		message = response.choices[0].message
		messages.append(message)

		if message.tool_calls:
			for tool_call in message.tool_calls:
				result_message = call_function(tool_call, args.verbose)
				messages.append(result_message)
				if not result_message["content"]:
					raise Exception("Result message content is empty. Please check the function execution.")
				if args.verbose is True:
					print(f"-> {result_message['content']}")
		else: 
			if response.usage is None:
				raise Exception("Response usage is None. Please check the API response.")

			if args.verbose is True:
				print(f"User prompt: {args.user_prompt}")
				print(f"Prompt tokens: {response.usage.prompt_tokens}")
				print(f"Response tokens: {response.usage.completion_tokens}")
			print(f"Response: ")
			print(response.choices[0].message.content)
			break # Exit the loop if no tool calls are present
	else: 	
		print("Maximum number of iterations reached. Exiting.")
		exit(1)

if __name__ == "__main__":
    main()



