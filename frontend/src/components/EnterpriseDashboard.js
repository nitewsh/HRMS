import React, { useEffect, useState } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell
} from "recharts";

const API = "http://127.0.0.1:8002";
const COLORS = ["#22c55e", "#facc15", "#ef4444"];

export default function EnterpriseDashboard() {

    const [dashboard, setDashboard] = useState(null);
    const [riskDist, setRiskDist] = useState([]);
    const [payrollTrend, setPayrollTrend] = useState([]);

    useEffect(() => {
        loadDashboard();
        loadRiskDistribution();
        loadPayrollTrend();
    }, []);

    const loadDashboard = async () => {
        try {
            const res = await axios.get(`${API}/overview/dashboard`);
            setDashboard(res.data);
        } catch (err) {
            console.error("Dashboard load failed", err);
        }
    };

    const loadRiskDistribution = async () => {
        try {
            const res = await axios.get(`${API}/overview/risk-distribution`);
            setRiskDist(res.data);
        } catch (err) {
            console.error("Risk distribution failed", err);
        }
    };

    const loadPayrollTrend = async () => {
        try {
            const res = await axios.get(`${API}/overview/payroll-trend`);
            setPayrollTrend(res.data);
        } catch (err) {
            console.error("Payroll trend failed", err);
        }
    };

    if (!dashboard) return <p>Loading dashboard...</p>;

    return (
        <div>
            <h2>Executive / CEO Dashboard</h2>

            {/* KPI CARDS */}
            <div className="kpi-row">
                <div className="kpi">
                    Total Headcount<br />
                    <b>{dashboard.total_headcount}</b>
                </div>

                <div className="kpi">
                    Active Employees<br />
                    <b>{dashboard.active_employees}</b>
                </div>

                <div className="kpi">
                    Avg Performance Rating<br />
                    <b>{dashboard.avg_performance_rating}</b>
                </div>

                <div className="kpi">
                    Attrition Risk %<br />
                    <b>{dashboard.attrition_risk_percentage}%</b>
                </div>
            </div>

            {/* RISK DISTRIBUTION PIE */}
            <h3>Attrition Risk Distribution</h3>
            <ResponsiveContainer width="100%" height={300}>
                <PieChart>
                    <Pie
                        data={riskDist}
                        dataKey="value"
                        nameKey="name"
                        outerRadius={100}
                        label
                    >
                        {riskDist.map((_, i) => (
                            <Cell key={i} fill={COLORS[i % COLORS.length]} />
                        ))}
                    </Pie>
                    <Tooltip />
                </PieChart>
            </ResponsiveContainer>

            {/* PAYROLL TREND BAR */}
            <h3>Payroll Trend</h3>
            <ResponsiveContainer width="100%" height={300}>
                <BarChart data={payrollTrend}>
                    <XAxis dataKey="month" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="payroll" fill="#4f6df5" />
                </BarChart>
            </ResponsiveContainer>

        </div>
    );
}
