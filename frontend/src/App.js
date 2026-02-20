import React, { useState } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";

import ExecutiveDashboard from "./components/ExecutiveDashboard";
import ResumeModule from "./components/ResumeModule";
import WorkforcePlanning from "./components/WorkforcePlanning";
import PerformanceTalent from "./components/PerformanceTalent";
import HROperations from "./components/HROperations";
import AttritionRisk from "./components/AttritionRisk";
import Governance from "./components/Governance";
import TalentIntelligence from "./components/TalentIntelligence";
import TaskManagement from "./components/TaskManagement";
import ActionCenter from "./components/ActionCenter";

import Login from "./pages/Login";
import Signup from "./pages/Signup";
import ProtectedRoute from "./components/ProtectedRoute";

import "./App.css";

/* ================= DASHBOARD LAYOUT COMPONENT ================= */

function DashboardLayout() {

  const [page, setPage] = useState("executive");
  const [darkMode, setDarkMode] = useState(false);

  const pageTitles = {
    executive: "Executive Dashboard",
    resume: "AI Resume Intelligence",
    workforce: "Workforce Planning",
    performance: "Performance & Talent",
    hrops: "HR Operations",
    attrition: "Attrition Risk Analytics",
    governance: "Governance & Audit",
    talent: "Talent Intelligence",
    tasks: "Task Management System",
    action: "HR Action Center"
  };

  const renderPage = () => {
    switch (page) {
      case "executive": return <ExecutiveDashboard />;
      case "resume": return <ResumeModule />;
      case "workforce": return <WorkforcePlanning />;
      case "performance": return <PerformanceTalent />;
      case "hrops": return <HROperations />;
      case "attrition": return <AttritionRisk />;
      case "governance": return <Governance />;
      case "talent": return <TalentIntelligence />;
      case "tasks": return <TaskManagement />;
      case "action": return <ActionCenter />;
      default: return <ExecutiveDashboard />;
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("token_expiry");
    window.location.href = "/login";
  };

  return (
    <div className={`layout ${darkMode ? "dark-mode" : ""}`}>

      {/* ================= SIDEBAR ================= */}
      <aside className="sidebar">

        <h2 className="sidebar-title">INNODATATICS</h2>

        <button
          className={page === "executive" ? "active-link" : ""}
          onClick={() => setPage("executive")}
        >
          Executive Dashboard
        </button>

        <button
          className={page === "resume" ? "active-link" : ""}
          onClick={() => setPage("resume")}
        >
          Resume Intelligence
        </button>

        <button
          className={page === "workforce" ? "active-link" : ""}
          onClick={() => setPage("workforce")}
        >
          Workforce Planning
        </button>

        <button
          className={page === "performance" ? "active-link" : ""}
          onClick={() => setPage("performance")}
        >
          Performance & Talent
        </button>

        <button
          className={page === "hrops" ? "active-link" : ""}
          onClick={() => setPage("hrops")}
        >
          HR Operations
        </button>

        <button
          className={page === "attrition" ? "active-link" : ""}
          onClick={() => setPage("attrition")}
        >
          Attrition Risk
        </button>

        <button
          className={page === "governance" ? "active-link" : ""}
          onClick={() => setPage("governance")}
        >
          Governance
        </button>

        <button
          className={page === "talent" ? "active-link" : ""}
          onClick={() => setPage("talent")}
        >
          Talent Intelligence
        </button>

        <button
          className={page === "tasks" ? "active-link" : ""}
          onClick={() => setPage("tasks")}
        >
          Task Management
        </button>

        <button
          className={page === "action" ? "active-link" : ""}
          onClick={() => setPage("action")}
        >
          Action Center
        </button>

      </aside>

      {/* ================= MAIN CONTENT ================= */}
      <div className="content">

        <div className="header">
          <h1>{pageTitles[page]}</h1>

          <div>
            <button onClick={() => setDarkMode(!darkMode)}>
              {darkMode ? "Light Mode" : "Dark Mode"}
            </button>

            <button
              onClick={handleLogout}
              style={{
                marginLeft: "15px",
                backgroundColor: "#d9534f",
                color: "white"
              }}
            >
              Logout
            </button>
          </div>
        </div>

        {renderPage()}

      </div>

    </div>
  );
}

/* ================= MAIN APP ROUTER ================= */

export default function App() {
  return (
    <Router>
      <Routes>

        <Route path="/" element={<Navigate to="/login" />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />

        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <DashboardLayout />
            </ProtectedRoute>
          }
        />

      </Routes>
    </Router>
  );
}