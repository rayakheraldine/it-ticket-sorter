from dotenv import load_dotenv
from google import genai
from google.genai import types
from pathlib import Path
from src.schema import TicketLabel, LLMOutput
from src.priority import apply_modifiers

load_dotenv()            
client = genai.Client()  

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

     

def classify(ticket_text: str, dept: str, vip: bool) -> TicketLabel:
    user_message = (
        f"Ticket: {ticket_text}\n"
        f"Requester department: {dept}\n"
        f"VIP: {'yes' if vip else 'no'}"
    )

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


if __name__ == "__main__":
    label = classify(
        ticket_text="Excel crashes on open since this morning's update. I can't do the month-end close without it and it's due today.",
        dept="Finance",
        vip=False,   # or True, per T001
    )
    print(label)
