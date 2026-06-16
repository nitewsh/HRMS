import React, { useEffect, useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8002";

export default function TalentIntelligence() {

    const [avgByEmployee, setAvgByEmployee] = useState([]);
    const [topPerformers, setTopPerformers] = useState([]);
    const [lowPerformers, setLowPerformers] = useState([]);
    const [matrix, setMatrix] = useState(Array(9).fill(0));
    const [loading, setLoading] = useState(true);

    /* ================= LOAD DATA ================= */

    const loadData = async () => {
        try {
            setLoading(true);

            const avgRes = await axios.get(`${API}/performance/average-by-employee`);
            const topRes = await axios.get(`${API}/performance/top-performers`);
            const lowRes = await axios.get(`${API}/performance/low-performers`);

            setAvgByEmployee(avgRes.data || []);
            setTopPerformers(topRes.data || []);
            setLowPerformers(lowRes.data || []);

            buildMatrix(avgRes.data || []);

        } catch (err) {
            console.error("Talent module load failed", err);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        loadData();
    }, []);

    /* ================= 9-BOX MATRIX LOGIC ================= */

    const buildMatrix = (data) => {

        if (!Array.isArray(data)) {
            setMatrix(Array(9).fill(0));
            return;
        }

        const boxes = Array(9).fill(0);

        data.forEach(emp => {

            const rating = emp.average_rating || 0;

            // Performance Levels
            const perfLevel =
                rating >= 4 ? 2 :
                    rating >= 2.5 ? 1 :
                        0;

            // Simulated potential logic (since backend doesn't provide it)
            const potential =
                rating >= 4 ? 2 :
                    rating >= 3 ? 1 :
                        0;

            const index = potential * 3 + perfLevel;

            if (index >= 0 && index < 9) {
                boxes[index] += 1;
            }
        });

        setMatrix(boxes);
    };

    if (loading) return <p>Loading Talent Intelligence...</p>;

    const totalEmployees = avgByEmployee.length;

    const highRisk = lowPerformers.length;

    const highPotential = topPerformers.length;

    return (
        <div>

            {/* ================= KPI CARDS ================= */}

            <div className="kpi-grid">

                <div className="card">
                    <h3>Total Employees</h3>
                    <p>{totalEmployees}</p>
                </div>

                <div className="card">
                    <h3>High Risk (Low Performers)</h3>
                    <p>{highRisk}</p>
                </div>

                <div className="card">
                    <h3>High Potential (Top Performers)</h3>
                    <p>{highPotential}</p>
                </div>

            </div>

            {/* ================= 9-BOX MATRIX ================= */}

            <div className="card" style={{ marginTop: 40 }}>
                <h3>9-Box Talent Matrix (Minimal View)</h3>

                <div style={{
                    display: "grid",
                    gridTemplateColumns: "repeat(3, 1fr)",
                    gap: 10,
                    textAlign: "center"
                }}>
                    {matrix.map((count, i) => (
                        <div
                            key={i}
                            style={{
                                padding: 20,
                                background: "#f3f4f6",
                                borderRadius: 8
                            }}
                        >
                            <strong>{count}</strong>
                        </div>
                    ))}
                </div>

                <p style={{ marginTop: 10, fontSize: 12 }}>
                    Bottom-left = Low Perf / Low Potential | Top-right = High Perf / High Potential
                </p>
            </div>

            {/* ================= TALENT RISK SIGNALS ================= */}

            <div className="card" style={{ marginTop: 40 }}>
                <h3>Talent Risk Signals</h3>

                {avgByEmployee.map(e => {

                    const isLow = lowPerformers.find(l => l.employee_id === e.employee_id);
                    const isTop = topPerformers.find(t => t.employee_id === e.employee_id);

                    return (
                        <div key={e.employee_id} style={{ marginBottom: 8 }}>
                            Employee {e.employee_id} —
                            {isLow ? " ⚠ Performance Risk" : ""}
                            {isTop ? " ⭐ High Potential" : ""}
                        </div>
                    );
                })}
            </div>

        </div>
    );
}
