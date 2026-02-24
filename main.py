from fastapi import FastAPI, File, UploadFile
import shutil
import os
import uuid
from inference import load_model, predict
from fastapi.middleware.cors import CORSMiddleware
import uvicorn


app = FastAPI()

# Allow CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow requests from any frontend (or set specific domains)
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# Load model at startup
model = load_model(num_classes=4)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)  # Ensure the upload directory exists

@app.post("/predict/")
async def predict_tumor(file: UploadFile = File(...)):
    try:
        # Reject non-image files
        if not file.content_type.startswith("image/"):
            return {"error": "Uploaded file is not an image"}

        # Safe filename
        filename = f"{uuid.uuid4()}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)

        # Save file
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Predict
        tumor_type, confidence, energy, is_ood = predict(file_path, model)

        # Cleanup
        os.remove(file_path)

        is_ood = tumor_type == "(Out-Of-Distribution[OOD] issue) - Not a Brain MRI"

        confidence_out = round(confidence, 4) if confidence is not None else None
        energy_out = round(energy, 4) if energy is not None else None
        return {
            "prediction": tumor_type,
            "confidence": confidence_out,
            "energy": energy_out,
            "is_ood": is_ood
        }

    except Exception as e:
        return {"error": str(e)}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=False)


# Important note:
# is_ood is to give ans of the following question 
# Did the model decide this input is outside its training distribution at the model-confidence level?
# that means if is_ood is true that means model itself says "This does not look like anything I was trained on"(cross the OOD threshold)
# and if it is false then The energy score did NOT cross the OOD threshold, BUT your pre-model sanity checks rejected it.

# to run the main file paste the followig code 
# uvicorn main:app --reload

# for running the docker paste the following code 
# docker run -p 80:80 brain-tumor-classifier


# How to redeploy the whole code all commands are below!

# Rebuild Your Docker Image - docker build -t fastapi-backend .
# Push Image to Google Container - docker tag fastapi-backend gcr.io/brain-tumor-api-452803/fastapi-backend
# Updated Image to Google Container - docker push gcr.io/brain-tumor-api-452803/fastapi-backend
# Deploy the Updated Image to Cloud Run
# gcloud run deploy fastapi-backend --image gcr.io/brain-tumor-api-452803/fastapi-backend --platform managed --region us-central1 --allow-unauthenticated --memory 2Gi --timeout=300s

