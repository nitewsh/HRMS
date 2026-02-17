import React, { useEffect, useState } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer
} from "recharts";

const API = "http://127.0.0.1:8000";

export default function AttritionRisk() {

    const [summary, setSummary] = useState(null);
    const [distribution, setDistribution] = useState([]);
    const [drivers, setDrivers] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        loadAll();
    }, []);

    const loadAll = async () => {
        try {
            setLoading(true);

            const [
                summaryRes,
                distributionRes,
                driversRes
            ] = await Promise.all([
                axios.get(`${API}/attrition/summary`),
                axios.get(`${API}/attrition/distribution`),
                axios.get(`${API}/attrition/drivers`)
            ]);

            // ✅ SUMMARY
            setSummary(summaryRes.data || {});

            // ✅ DISTRIBUTION (object → array safe)
            const rawDist = distributionRes.data;

            if (Array.isArray(rawDist)) {
                setDistribution(rawDist);
            } else if (rawDist && typeof rawDist === "object") {
                const formatted = Object.entries(rawDist).map(([key, value]) => ({
                    risk_level: key,
                    count: value
                }));
                setDistribution(formatted);
            } else {
                setDistribution([]);
            }

            // ✅ DRIVERS
            const rawDrivers = driversRes.data;
            setDrivers(Array.isArray(rawDrivers) ? rawDrivers : []);

        } catch (err) {
            console.error("Attrition load failed:", err);
            setSummary({});
            setDistribution([]);
            setDrivers([]);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <p>Loading attrition analytics...</p>;

    return (
        <div>

            <h2>Attrition Risk Analytics</h2>

            {/* ================= KPI CARDS ================= */}
            <div className="kpi-grid">

                <div className="card">
                    <h3>Total Headcount</h3>
                    <p>{summary.total_headcount || 0}</p>
                </div>

                <div className="card">
                    <h3>High Risk Employees</h3>
                    <p>{summary.high_risk || 0}</p>
                </div>

                <div className="card">
                    <h3>Medium Risk</h3>
                    <p>{summary.medium_risk || 0}</p>
                </div>

                <div className="card">
                    <h3>Low Risk</h3>
                    <p>{summary.low_risk || 0}</p>
                </div>

                <div className="card">
                    <h3>High Risk %</h3>
                    <p>{summary.high_risk_percent || 0}%</p>
                </div>

            </div>

            {/* ================= RISK DISTRIBUTION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Risk Distribution</h3>

                {distribution.length === 0 ? (
                    <p>No employees available</p>
                ) : (
                    <ResponsiveContainer width="100%" height={300}>
                        <BarChart data={distribution}>
                            <XAxis dataKey="risk_level" />
                            <YAxis />
                            <Tooltip />
                            <Bar dataKey="count" fill="#ef4444" />
                        </BarChart>
                    </ResponsiveContainer>
                )}
            </div>

            {/* ================= RISK DRIVERS ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Top Risk Drivers</h3>

                {drivers.length === 0 ? (
                    <p>No active risk drivers detected</p>
                ) : (
                    <ul>
                        {drivers.map((d, i) => (
                            <li key={i}>
                                {d.driver} — {d.count} employees
                            </li>
                        ))}
                    </ul>
                )}
            </div>

        </div>
    );
}
