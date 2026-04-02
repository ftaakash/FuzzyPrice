import "@/App.css";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Landing from "@/pages/Landing";
import Simulator from "@/pages/Simulator";
import ApiDocs from "@/pages/ApiDocs";

function App() {
  return (
    <div className="App">
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/simulator" element={<Simulator />} />
          <Route path="/docs" element={<ApiDocs />} />
        </Routes>
      </BrowserRouter>
    </div>
  );
}

export default App;
