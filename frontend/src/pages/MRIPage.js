import React, { useState } from "react";
import axios from "axios";

function MRIPage() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [prediction, setPrediction] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleFileChange = (event) => {
    const file = event.target.files[0];
    setSelectedFile(file);
    console.log("Selected file:", file);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      alert("Please select an image.");
      return;
    }

    const formData = new FormData();
    formData.append("file", selectedFile);

    setLoading(true);
    try {
      const response = await axios.post(
        "https://Mayuri02-brain-tumor-mri-backend.hf.space/predict/",
        formData
      );
      console.log("API response:", response.data);
      setPrediction(response.data);
    } catch (error) {
      console.error("Error uploading file:", error);
      alert("Failed to process the image.");
    }
    setLoading(false);
  };

  // New: Clear everything
  const handleClear = () => {
    setSelectedFile(null);
    setPrediction(null);
    setLoading(false);
    // Reset file input manually
    document.getElementById("fileInput").value = "";
  };

  return (
    <div className="flex flex-col items-center justify-center min-h-screen bg-gray-50 p-6">
      <h1 className="text-3xl font-bold text-gray-700">Upload Your MRI Scan</h1>

      <input
        type="file"
        id="fileInput"
        accept="image/*"
        onChange={handleFileChange}
        className="mt-4 p-2 border rounded-lg shadow"
      />

      <button
        onClick={handleUpload}
        className="mt-4 bg-[#586b92] hover:bg-[#4a5e76] text-white font-semibold py-3 px-6 rounded-lg shadow-lg transition duration-300"
      >
        Analyze MRI
      </button>

      {loading && <p className="mt-4 text-blue-500">Processing...</p>}

      {prediction && (
        <div className="mt-6 p-4 bg-white rounded-lg shadow-lg text-center">
          <h2 className="text-2xl font-bold text-gray-700">Prediction:</h2>

          {prediction.is_ood ? (
            <p className="text-lg font-semibold text-red-600">
              {prediction.prediction} (Out-of-Distribution)
            </p>
          ) : (
            <p className="text-lg font-semibold text-blue-600">
              {prediction.prediction}
            </p>
          )}

          <p className="text-lg text-gray-600">
            Confidence: {prediction.confidence != null ? `${(prediction.confidence * 100).toFixed(2)}%` : "null"}
          </p>

          <p className="text-lg text-gray-600">
            Energy: {prediction.energy != null ? prediction.energy : "N/A"}
          </p>
        </div>
      )}

      <button
        onClick={handleClear}
        className="mt-4 bg-gray-200 hover:bg-gray-300 text-gray-700 font-semibold py-2 px-4 rounded-lg shadow transition duration-300"
      >
        Clear
      </button>
    </div>
  );
}

export default MRIPage;
