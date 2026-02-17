import React, { useEffect, useState } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    LineChart,
    Line
} from "recharts";

const API = "http://127.0.0.1:8000";

export default function ExecutiveDashboard() {

    const [dashboard, setDashboard] = useState({});
    const [headcountRegion, setHeadcountRegion] = useState([]);
    const [attritionTrend, setAttritionTrend] = useState([]);
    const [alerts, setAlerts] = useState([]);
    const [loading, setLoading] = useState(true);

    const safeObject = (data) =>
        data && typeof data === "object" ? data : {};

    const safeArray = (data) =>
        Array.isArray(data) ? data : [];

    useEffect(() => {

        const loadExecutiveData = async () => {
            try {
                setLoading(true);

                const [
                    dashboardRes,
                    regionRes,
                    attritionRes,
                    alertsRes
                ] = await Promise.all([
                    axios.get(`${API}/overview/dashboard`),
                    axios.get(`${API}/overview/headcount-by-region`),
                    axios.get(`${API}/overview/attrition-trend`),
                    axios.get(`${API}/overview/alerts`)
                ]);

                setDashboard(safeObject(dashboardRes.data));
                setHeadcountRegion(safeArray(regionRes.data));
                setAttritionTrend(safeArray(attritionRes.data));
                setAlerts(safeArray(alertsRes.data));

            } catch (err) {
                console.error("Executive Dashboard Load Error:", err);
            } finally {
                setLoading(false);
            }
        };

        loadExecutiveData();

    }, []);

    if (loading) return <p>Loading Executive Dashboard...</p>;

    return (
        <div>

            <h2>Executive HR Command Center</h2>

            {/* ================= ALERTS ================= */}

            {alerts.length > 0 && (
                <div className="card" style={{ marginBottom: 20 }}>
                    <h3>Executive Alerts</h3>
                    {alerts.map((a, i) => (
                        <p key={i}>
                            <strong>{a.type}</strong> ({a.severity}) — {a.message}
                        </p>
                    ))}
                </div>
            )}

            {/* ================= KPI GRID ================= */}

            <div className="kpi-grid">

                <div className="card">
                    <h3>Total Headcount</h3>
                    <p>{dashboard.workforce?.total_headcount || 0}</p>
                </div>

                <div className="card">
                    <h3>Active Employees</h3>
                    <p>{dashboard.workforce?.active_employees || 0}</p>
                </div>

                <div className="card">
                    <h3>Average Rating</h3>
                    <p>{dashboard.performance?.average_rating || 0}</p>
                </div>

                <div className="card">
                    <h3>High Attrition Risk</h3>
                    <p>{dashboard.attrition?.high_risk_employees || 0}</p>
                </div>

                <div className="card">
                    <h3>Absenteeism Rate</h3>
                    <p>{dashboard.attendance?.absenteeism_rate || 0}%</p>
                </div>

                <div className="card">
                    <h3>Total Payroll</h3>
                    <p>₹ {dashboard.payroll?.total_payroll || 0}</p>
                </div>

                <div className="card">
                    <h3>Cost Per Head</h3>
                    <p>₹ {dashboard.payroll?.cost_per_head || 0}</p>
                </div>

                <div className="card">
                    <h3>Open Positions</h3>
                    <p>{dashboard.hiring?.open_positions || 0}</p>
                </div>

            </div>

            {/* ================= HEADCOUNT BY REGION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Headcount by Region</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={headcountRegion}>
                        <XAxis dataKey="region" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* ================= ATTRITION TREND ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Attrition Risk Trend</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={attritionTrend}>
                        <XAxis dataKey="month" />
                        <YAxis />
                        <Tooltip />
                        <Line
                            type="monotone"
                            dataKey="high_risk_count"
                            stroke="#dc2626"
                            strokeWidth={3}
                        />
                    </LineChart>
                </ResponsiveContainer>
            </div>

        </div>
    );
}
