from transformers import DistilBertTokenizer, DistilBertForSequenceClassification
import torch
import torch.nn.functional as F

MODEL_PATH = "distilbert_emotion_model" 

tokenizer = DistilBertTokenizer.from_pretrained(MODEL_PATH)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_PATH)

model.eval()

def predict_emotion(text, label_encoder):
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=128
    )

    with torch.no_grad():
        outputs = model(**inputs)

    logits = outputs.logits

    probs = F.softmax(logits, dim=1)

    confidence, predicted_class = torch.max(probs, dim=1)

    emotion = label_encoder.inverse_transform([predicted_class.item()])[0]

    return {
        "emotion": emotion,
        "confidence": float(confidence.item())
    }