from pydantic import BaseModel,Field
from typing import Literal

class TicketLabel(BaseModel):
    category: Literal["Access & Accounts","Hardware","Network & VPN",
                      "Software & Apps","Email & Collaboration","Security" , "Needs Info","Not IT"]
    #reasoning: str
    priority: Literal["P1", "P2", "P3", "P4"]
    team: Literal["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage","Referral"]
    base_priority: Literal["P1", "P2", "P3", "P4"] | None = None
    has_deadline: bool | None = None
    reasoning: str | None = None   

class LLMOutput(BaseModel):
    category: Literal["Access & Accounts","Hardware","Network & VPN",
                      "Software & Apps","Email & Collaboration","Security" , "Needs Info","Not IT"]        # same values as TicketLabel
    base_priority: Literal["P1", "P2", "P3", "P4"]
    reasoning: str
    has_deadline: bool            

class TicketRequest(BaseModel):
    text: str = Field(min_length=1)
    dept: str
    vip: bool