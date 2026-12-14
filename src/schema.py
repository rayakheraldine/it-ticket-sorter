from pydantic import BaseModel
from typing import Literal

class TicketLabel(BaseModel):
    category: Literal["Access & Accounts","Hardware","Network & VPN",
                      "Software & Apps","Email & Collaboration","Security" , "Needs Info"]
    #reasoning: str
    priority: Literal["P1", "P2", "P3", "P4"]
    team: Literal["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]   

class LLMOutput(BaseModel):
    category: Literal["Access & Accounts","Hardware","Network & VPN",
                      "Software & Apps","Email & Collaboration","Security" , "Needs Info"]        # same values as TicketLabel
    team: Literal["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]   
    base_priority: Literal["P1", "P2", "P3", "P4"]   # impact × workaround only
    has_deadline: bool            # ticket states "today" or "tomorrow"
