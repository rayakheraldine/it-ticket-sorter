from fastapi import FastAPI, HTTPException
from src.schema import TicketRequest, TicketLabel
from src import classifier


app = FastAPI()

@app.post("/classify", response_model=TicketLabel)
def classify_ticket(req: TicketRequest):
    try:
        return classifier.classify(req.text,req.dept,req.vip)
    except(classifier.ClassificationError, classifier.errors.APIError) as e:
        raise HTTPException(status_code=503, detail="Classification service unavailable, try again later") from e
    