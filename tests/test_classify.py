import pytest
from src.classifier import classify

def test_classify():
    ticket_text = "Excel crashes on open since this morning's update. I can't do the month-end close without it and it's due today."
    dept = "Finance"
    vip = False

    label = classify(ticket_text, dept, vip)

    assert label.category in ["Access & Accounts", "Hardware", "Network & VPN",
                              "Software & Apps", "Email & Collaboration", "Security", "Needs Info"]
    assert label.priority in ["P1", "P2", "P3", "P4"]
    assert label.team in ["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]

def test_classify_with_vip():
    ticket_text = "My laptop is not booting up and I have an urgent presentation tomorrow."
    dept = "Sales"
    vip = True

    label = classify(ticket_text, dept, vip)

    assert label.category in ["Access & Accounts", "Hardware", "Network & VPN",
                              "Software & Apps", "Email & Collaboration", "Security", "Needs Info"]
    assert label.priority in ["P1", "P2", "P3", "P4"]
    assert label.team in ["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]

def test_classify_with_deadline():
    ticket_text = "The server is down and we need it fixed by tomorrow for the client demo."
    dept = "IT"
    vip = False

    label = classify(ticket_text, dept, vip)

    assert label.category in ["Access & Accounts", "Hardware", "Network & VPN",
                              "Software & Apps", "Email & Collaboration", "Security", "Needs Info"]
    assert label.priority in ["P1", "P2", "P3", "P4"]
    assert label.team in ["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]

def test_classify_with_vip_and_deadline():
    ticket_text = "The network is down and we have a critical client meeting tomorrow."
    dept = "Operations"
    vip = True

    label = classify(ticket_text, dept, vip)

    assert label.category in ["Access & Accounts", "Hardware", "Network & VPN",
                              "Software & Apps", "Email & Collaboration", "Security", "Needs Info"]
    assert label.priority in ["P1", "P2", "P3", "P4"]
    assert label.team in ["Identity team", "Desktop Support", "NetOps", "App Support","SecOps","Triage"]