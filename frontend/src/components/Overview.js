import React, { useEffect, useState } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    PieChart,
    Pie,
    Cell,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer
} from "recharts";

const API = "http://127.0.0.1:8002";

export default function Overview() {

    const [overview, setOverview] = useState({});
    const [performanceDist, setPerformanceDist] = useState([]);
    const [attritionDist, setAttritionDist] = useState([]);
    const [headcountByTeam, setHeadcountByTeam] = useState([]);

    /* ================= LOAD ALL DATA ================= */

    const loadAll = async () => {

        const overviewRes = await axios.get(`${API}/overview`);
        setOverview(overviewRes.data);

        const perfRes = await axios.get(`${API}/performance/distribution`);
        setPerformanceDist(
            Object.entries(perfRes.data).map(([rating, count]) => ({
                rating,
                count
            }))
        );

        const attritionRes = await axios.get(`${API}/attrition/distribution`);
        setAttritionDist(
            Object.entries(attritionRes.data).map(([risk, count]) => ({
                risk,
                count
            }))
        );

        const teamRes = await axios.get(`${API}/workforce/headcount-by-team`);
        setHeadcountByTeam(teamRes.data);
    };

    useEffect(() => {
        loadAll();
    }, []);

    /* ================= UI ================= */

    return (
        <div>

            {/* ================= KPI GRID ================= */}

            <div className="kpi-grid">

                <div className="card">
                    <h3>Total Headcount</h3>
                    <p>{overview.total_headcount}</p>
                </div>

                <div className="card">
                    <h3>Active Employees</h3>
                    <p>{overview.active_employees}</p>
                </div>

                <div className="card">
                    <h3>Average Rating</h3>
                    <p>{overview.average_rating}</p>
                </div>

                <div className="card">
                    <h3>High Risk Employees</h3>
                    <p>{overview.high_risk_employees}</p>
                </div>

                <div className="card">
                    <h3>Monthly Payroll</h3>
                    <p>₹ {overview.monthly_payroll}</p>
                </div>

            </div>

            {/* ================= PERFORMANCE DISTRIBUTION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Performance Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={performanceDist}>
                        <XAxis dataKey="rating" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* ================= ATTRITION DISTRIBUTION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Attrition Risk Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                        <Pie
                            data={attritionDist}
                            dataKey="count"
                            nameKey="risk"
                            outerRadius={100}
                        >
                            {attritionDist.map((entry, index) => (
                                <Cell key={index} fill={["#16a34a", "#facc15", "#dc2626"][index % 3]} />
                            ))}
                        </Pie>
                        <Tooltip />
                    </PieChart>
                </ResponsiveContainer>
            </div>

            {/* ================= HEADCOUNT BY TEAM ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Headcount by Team</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={headcountByTeam}>
                        <XAxis dataKey="team" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#0ea5e9" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

        </div>
    );
}
