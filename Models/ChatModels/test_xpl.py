import sys
import os
from openai import OpenAI

# Ensure we can print unicode characters like emojis to the Windows console
sys.stdout.reconfigure(encoding='utf-8')

# We use os.getenv to avoid KeyError if the environment variable is missing for some reason, 
# although we will provide it during runtime.
client = OpenAI(base_url="https://api.experientiallabs.ai/v1", api_key=os.environ["EXPLABS_API_KEY"])
response = client.chat.completions.create(
    model="gpt-6-astra",
    messages=[{"role": "user", "content": "Hello from my product"}],
)
print(response.choices[0].message.content)
