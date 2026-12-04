
import os
import csv
from datetime import datetime
from dotenv import load_dotenv
from openai import OpenAI

# 1. Load API key and configuration
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

MODEL = os.getenv("MODEL", "gpt-6-luna")

# Prices in USD per 1 million tokens.
# Set these to the rates for your selected model.
INPUT_RATE = float(os.getenv("INPUT_RATE", "0.05"))
OUTPUT_RATE = float(os.getenv("OUTPUT_RATE", "0.25"))


# 2. Send a request to the Chat Completion API
def get_completion(prompt):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    # Extract generated answer
    answer = response.choices[0].message.content

    # 3. Extract actual token usage
    usage = response.usage

    input_tokens = usage.prompt_tokens
    output_tokens = usage.completion_tokens
    total_tokens = usage.total_tokens

    # 4. Calculate estimated cost
    input_cost = (input_tokens / 1_000_000) * INPUT_RATE
    output_cost = (output_tokens / 1_000_000) * OUTPUT_RATE
    total_cost = input_cost + output_cost

    # 5. Display analysis
    print("\n========== AI RESPONSE ==========")
    print(answer)

    print("\n========== TOKEN ANALYSIS ==========")
    print(f"Input tokens:  {input_tokens}")
    print(f"Output tokens: {output_tokens}")
    print(f"Total tokens:  {total_tokens}")

    print("\n========== COST ANALYSIS ==========")
    print(f"Input cost:  ${input_cost:.8f}")
    print(f"Output cost: ${output_cost:.8f}")
    print(f"Total cost:  ${total_cost:.8f}")

    # 6. Save results to CSV
    save_results(
        prompt,
        input_tokens,
        output_tokens,
        total_tokens,
        total_cost
    )


# 7. Save each API request in a CSV file
def save_results(prompt, input_tokens, output_tokens,
                 total_tokens, total_cost):

    file_exists = os.path.isfile("usage_report.csv")

    with open("usage_report.csv", "a", newline="",
              encoding="utf-8") as file:

        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Timestamp",
                "Model",
                "Prompt",
                "Input Tokens",
                "Output Tokens",
                "Total Tokens",
                "Estimated Cost USD"
            ])

        writer.writerow([
            datetime.now().isoformat(),
            MODEL,
            prompt,
            input_tokens,
            output_tokens,
            total_tokens,
            total_cost
        ])


# 8. Main program
if __name__ == "__main__":

    user_prompt = input("Enter your question: ")

    get_completion(user_prompt)
