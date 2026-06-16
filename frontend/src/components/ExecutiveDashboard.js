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
    Line,
    Legend
} from "recharts";

const API = "http://127.0.0.1:8002";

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
                    alertsRes,
                    trendRes
                ] = await Promise.all([
                    axios.get(`${API}/overview/dashboard`),
                    axios.get(`${API}/overview/headcount-by-region`),
                    axios.get(`${API}/overview/alerts`),
                    axios.get(`${API}/attrition/trend`) // ✅ NEW ENDPOINT
                ]);

                setDashboard(safeObject(dashboardRes.data));
                setHeadcountRegion(safeArray(regionRes.data));
                setAlerts(safeArray(alertsRes.data));

                // Format trend safely
                const formattedTrend = safeArray(trendRes.data).map(item => ({
                    month: item.month,
                    high: item.high || 0,
                    medium: item.medium || 0,
                    low: item.low || 0
                }));

                setAttritionTrend(formattedTrend);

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

                {attritionTrend.length === 0 ? (
                    <p>No historical attrition data available yet.</p>
                ) : (
                    <ResponsiveContainer width="100%" height={300}>
                        <LineChart data={attritionTrend}>
                            <XAxis dataKey="month" />
                            <YAxis />
                            <Tooltip />
                            <Legend />

                            <Line
                                type="monotone"
                                dataKey="high"
                                stroke="#dc2626"
                                strokeWidth={3}
                                name="High Risk"
                            />

                            <Line
                                type="monotone"
                                dataKey="medium"
                                stroke="#f59e0b"
                                strokeWidth={3}
                                name="Medium Risk"
                            />

                            <Line
                                type="monotone"
                                dataKey="low"
                                stroke="#16a34a"
                                strokeWidth={3}
                                name="Low Risk"
                            />
                        </LineChart>
                    </ResponsiveContainer>
                )}
            </div>

        </div>
    );
}