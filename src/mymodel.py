from google.adk.models.lite_llm import LiteLlm
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

os.environ['LITELLM_LOG'] = 'DEBUG'

api_base_url = "https://aiplatform.dev51.cbf.dev.paypalinc.com/cosmosai/llm/v1"
api_key = os.getenv("API_KEY")
model_name = "gpt-4o-mini"

openai_model = LiteLlm(
    model=f"openai/{model_name}",
    api_base=api_base_url,
    api_key=api_key,
    extra_body={},
)