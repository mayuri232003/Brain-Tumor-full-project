import React from "react";
import ReactDOM from "react-dom/client"; // Import the new `createRoot` from ReactDOM
import { BrowserRouter as Router } from "react-router-dom";
import App from "./App"; // Importing the App component
import "./index.css"; // Importing TailwindCSS styles

const root = ReactDOM.createRoot(document.getElementById("root")); // Create a root for rendering
root.render(
  <Router>
    <App />
  </Router>
);
