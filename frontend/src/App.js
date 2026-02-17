import React, { useState } from "react";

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

import "./App.css";

export default function App() {

  /* ================= GLOBAL STATE ================= */

  const [page, setPage] = useState("executive");
  const [darkMode, setDarkMode] = useState(false);

  /* ================= PAGE TITLE MAP ================= */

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

  /* ================= PAGE RENDER ================= */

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

  /* ================= LAYOUT ================= */

  return (
    <div className={`layout ${darkMode ? "dark-mode" : ""}`}>

      {/* ================= SIDEBAR ================= */}
      <aside className="sidebar">

        {/* 🔥 UPDATED BRAND NAME */}
        <h2 className="sidebar-title">INNODATATICS</h2>

        {/* 🔥 Removed <hr /> that was creating the dot/space */}

        <button onClick={() => setPage("executive")}>
          Executive Dashboard
        </button>

        <button onClick={() => setPage("resume")}>
          Resume Intelligence
        </button>

        <button onClick={() => setPage("workforce")}>
          Workforce Planning
        </button>

        <button onClick={() => setPage("performance")}>
          Performance & Talent
        </button>

        <button onClick={() => setPage("hrops")}>
          HR Operations
        </button>

        <button onClick={() => setPage("attrition")}>
          Attrition Risk
        </button>

        <button onClick={() => setPage("governance")}>
          Governance
        </button>

        <button onClick={() => setPage("talent")}>
          Talent Intelligence
        </button>

        <button onClick={() => setPage("tasks")}>
          Task Management
        </button>

        <button onClick={() => setPage("action")}>
          Action Center
        </button>

      </aside>

      {/* ================= MAIN CONTENT ================= */}
      <div className="content">

        <div className="header">
          <h1>{pageTitles[page]}</h1>

          <button onClick={() => setDarkMode(!darkMode)}>
            {darkMode ? "Light Mode" : "Dark Mode"}
          </button>
        </div>

        {renderPage()}

      </div>

    </div>
  );
}
