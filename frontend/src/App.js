import React from "react";
import { BrowserRouter as Router, Navigate, Route, Routes } from "react-router-dom";

import Home from "./pages/Home";
import Interview from "./pages/Interview";
import Report from "./pages/Report";
import Demo from "./pages/Demo";

import DomainSelect from "./pages/DomainSelect";

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Home />} />
        <Route path="/setup" element={<DomainSelect />} />
        <Route path="/practice" element={<Interview />} />
        <Route path="/interview" element={<Navigate to="/setup" replace />} />
        <Route path="/demo" element={<Demo />} />
        <Route path="/report" element={<Report />} />
      </Routes>
    </Router>
  );
}

export default App;
