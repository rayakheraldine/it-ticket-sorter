from dotenv import load_dotenv
from google import genai
from google.genai import types,errors
from pathlib import Path
from src.schema import TicketLabel, LLMOutput
from src.priority import apply_modifiers
import time
from pydantic import ValidationError

GUIDE_PATH = Path(__file__).parent.parent / "docs" / "labelling-guide.md"
MODEL_INSTRUCTIONS = """
## Output instructions (for the model)
- base_priority: judge ONLY impact x workaround. Do NOT apply the VIP
  or deadline rules. They are applied later in code.
- has_deadline: true only if the ticket states a deadline of today or
  tomorrow. Weekday names and the word "urgent" alone do not count.
- category and team: follow the guide as written.
"""
SYSTEM_PROMPT = GUIDE_PATH.read_text(encoding="utf-8") + "\n\n" + MODEL_INSTRUCTIONS
MAX_ATTEMPTS = 3
RETRYABLE_CODES = {429, 500, 502, 503, 504}

load_dotenv()            
client = genai.Client()  

class ClassificationError(Exception):
    """Raised when the classification fails after multiple attempts."""
    pass

def classify(ticket_text: str, dept: str, vip: bool) -> TicketLabel:
    user_message = (
        f"Ticket: {ticket_text}\n"
        f"Requester department: {dept}\n"
        f"VIP: {'yes' if vip else 'no'}"
    )

    last_error = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=user_message,
                    config=types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        response_mime_type="application/json",
                        response_schema=LLMOutput.model_json_schema(),
                        temperature=0,
                    ),
                )
            llm_output = LLMOutput.model_validate_json(response.text)
            return TicketLabel(
                category=llm_output.category,
                priority=apply_modifiers(llm_output.base_priority, vip, llm_output.has_deadline),
                team=llm_output.team
            )
        except ValidationError as e:
            last_error = e
        except errors.APIError as e:
            last_error = e
            if e.code not in RETRYABLE_CODES:
                raise
            
        if attempt + 1 < MAX_ATTEMPTS:
            time.sleep(2 ** attempt)

    raise ClassificationError(
        f"Failed after {MAX_ATTEMPTS} attempts"
    ) from last_error

    
    

