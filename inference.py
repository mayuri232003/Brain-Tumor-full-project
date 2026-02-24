
import torch
import torchvision.models as models
import torch.nn as nn
# from google.cloud import storage    (I used this when I used google cloud services for this project)
import os
from PIL import Image
import torch.nn.functional as F
import torchvision.transforms as transforms

OOD_CONFIDENCE_THRESHOLD = 0.65
CLASS_NAMES = ['glioma', 'meningioma', 'notumor', 'pituitary']

# Define Google Cloud Storage details
# BUCKET_NAME = "brain-tumor-models"  # bucket name
MODEL_FILENAME = "best_model_4class.pth"
MODEL_PATH = os.path.join(os.getcwd(), 'best_model_4class.pth')  # Save model in the current directory

# Define device (use GPU if available)
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# this below code is used when I used google cloud
"""
'''Downloads the model file from Google Cloud Storage if not already present.'''
def download_model_from_gcs():
    '''Downloads the model file from Google Cloud Storage if not already present.'''
    
    # Ensure the directory exists before downloading
    model_dir = os.path.dirname(MODEL_PATH)
    if model_dir and not os.path.exists(model_dir):
        os.makedirs(model_dir)

    # Check if the model already exists locally
    if os.path.exists(MODEL_PATH):
        print(f"Model '{MODEL_FILENAME}' already exists locally. Skipping download.")
        return

    print(f"Downloading model '{MODEL_FILENAME}' from GCS...")

    try:
        # Initialize GCS client
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(MODEL_FILENAME)

        # Download the model to local path
        blob.download_to_filename(MODEL_PATH)
        print(f"Download complete: {MODEL_PATH}")

    except Exception as e:
        print(f"Error downloading model from GCS: {e}")
        raise

'''Loads the model after downloading from GCS.'''
def load_model(num_classes=3):
    '''Loads the model after downloading from GCS.'''
    download_model_from_gcs()  # Ensure model is available

    print("Loading model into memory...")  # ADD THIS LOG
    model = models.efficientnet_b0(weights=None)
    num_ftrs = model.classifier[1].in_features

    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(num_ftrs, num_classes)
    )

    try:
        model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
        model.to(device)
        model.eval()
        print("Model successfully loaded!")  # ADD THIS LOG
    except Exception as e:
        print(f"Error loading model: {e}")
        raise

    return model
"""

def load_model(num_classes=4):
    print("Loading model from local file...")

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model file '{MODEL_PATH}' not found. Please place best_model_4class.pth in the project directory."
        )

    model = models.efficientnet_b0(weights=None)
    num_ftrs = model.classifier[1].in_features

    model.classifier = nn.Sequential(
        nn.Dropout(0.3),
        nn.Linear(num_ftrs, num_classes)
    )

    model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    model.to(device)
    model.eval()

    print("Model successfully loaded!")
    return model


# Define transformation (same as used during training)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

def is_likely_brain_mri(image_tensor):
    # brain MRIs are usually centered, low background clutter
    mean_intensity = image_tensor.mean().item()
    std_intensity = image_tensor.std().item()

    if std_intensity < 0.04:
        return False  # blank or irrelevant image
    # Reject overly bright or dark non-MRI images
    if mean_intensity < 0.2 or mean_intensity > 0.8:
        return False
    
    return True


ENERGY_THRESHOLD = -5.075  # This is not guesswork(I have written the code for getting this in model_created file)

def predict(image_path, model):
    if not os.path.exists(image_path):
        return "Invalid file path", None, None, True

    # -------- Load & preprocess --------
    image = Image.open(image_path)
    if image.mode != "RGB":
        image = image.convert("RGB")

    image_tensor = transform(image).unsqueeze(0).to(device)

    # -------- OOD Stage 0: blank image check --------
    if image_tensor.std().item() < 0.01:
        return "(Out-Of-Distribution[OOD]) - Invalid / Blank Image", None, None, True

    # -------- Model inference --------
    with torch.no_grad():
        logits = model(image_tensor)

        energy = -torch.logsumexp(logits, dim=1).item()
        print("ENERGY:", energy)

        probs = F.softmax(logits, dim=1)
        confidence, predicted_class = torch.max(probs, dim=1)

    # -------- OOD Stage 1: ENERGY threshold --------
    if energy > ENERGY_THRESHOLD:
        return "(Out-Of-Distribution[OOD]) - Not a Brain MRI", None, energy, True

    # -------- In-distribution --------
    return (
        CLASS_NAMES[predicted_class.item()],
        confidence.item(),
        energy,
        False
    )



# I used this code to test the model is working in the locan machine.(this code is not used anywhere in main.py)
"""
# Main execution
if __name__ == "__main__":
    model = load_model()
    
    # Get the image path from command line argument or user input
    if len(sys.argv) > 1:
        image_path = sys.argv[1]  # Get image path from command line
    else:
        image_path = input("Enter the full path of the MRI image: ")  # Ask the user for an image path
    
    # Run prediction
    class_label, confidence = predict(image_path, model)
    
    if class_label is not None:
        print(f"Prediction: {class_label}, Confidence: {confidence:.4f}")
"""


# this is just for me to check whether the answer given by the model is correct or not.(older version of this project)
"""
in the folder "archive1", I have three files named "1", "2" and "3".
in these files there are images of three types of brain tumor as follows.
in file "1" there are images of "meningioma tumor", similarly in file "2" images of "glioma tumor" and in file 3, "pituitary tumor".

1 - "meningioma tumor"
2 - "glioma tumor"
3 - "pituitary tumor"
"""