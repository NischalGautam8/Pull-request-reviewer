import os
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    # Try reading from config if env not set
    import yaml
    try:
        with open(os.path.expanduser("~/.pr-bot/config.yaml"), "r") as f:
            config = yaml.safe_load(f)
            api_key = config.get("llm", {}).get("api_key")
    except:
        pass

if not api_key:
    print("No API key found")
    exit(1)

genai.configure(api_key=api_key)

print("Listing available models:")
try:
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Name: {m.name}, Display Name: {m.display_name}")
except Exception as e:
    print(f"Error: {e}")
