from pydantic import BaseModel
from typing import Literal

class TicketLabel(BaseModel):
    category: Literal["Access & Accounts","Hardware","Network & VPN",
                      "Software & Apps","Email & Collaboration","Security" , "Needs Info"]
    priority: Literal["P1", "P2", "P3", "P4"]
    team: Literal["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]   

