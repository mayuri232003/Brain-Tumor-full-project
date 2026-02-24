import React from "react";
import { Routes, Route } from "react-router-dom";
import MRIPage from "./pages/MRIPage";

function App() {
  return (
    <div className="bg-gray-100 min-h-screen">
      <Routes>
        <Route path="/" element={<MRIPage />} />
      </Routes>
    </div>
  );
}

export default App;
