import React, { useEffect, useState, useCallback } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer,
    CartesianGrid
} from "recharts";

const API = "http://127.0.0.1:8002";

export default function Governance() {

    /* ================= STATE ================= */

    const [logs, setLogs] = useState([]);
    const [summary, setSummary] = useState({});
    const [actionStats, setActionStats] = useState([]);
    const [recentActivity, setRecentActivity] = useState([]);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    /* ================= SAFE API ================= */

    const safeGet = async (url) => {
        try {
            const res = await axios.get(url);
            setError("");
            return res.data;
        } catch (err) {
            console.error("Governance API error:", err);
            setError("Backend not running or connection failed.");
            return null;
        }
    };

    /* ================= LOADERS ================= */

    const loadAuditLogs = useCallback(async () => {
        const data = await safeGet(`${API}/governance/audit-logs`);
        if (Array.isArray(data)) {
            setLogs(data);
        } else {
            setLogs([]);
        }
    }, []);

    const loadSummary = useCallback(async () => {
        const data = await safeGet(`${API}/governance/summary`);
        if (data) setSummary(data);
    }, []);

    const loadActionDistribution = useCallback(async () => {
        const data = await safeGet(`${API}/governance/action-distribution`);
        if (Array.isArray(data)) setActionStats(data);
    }, []);

    const loadRecentActivity = useCallback(async () => {
        const data = await safeGet(`${API}/governance/recent`);
        if (Array.isArray(data)) setRecentActivity(data);
    }, []);

    const refreshAll = async () => {
        setLoading(true);
        await Promise.all([
            loadAuditLogs(),
            loadSummary(),
            loadActionDistribution(),
            loadRecentActivity()
        ]);
        setLoading(false);
    };

    /* ================= INITIAL LOAD ================= */

    useEffect(() => {
        refreshAll();
    }, []);

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Loading Governance Data...</p>}

            {/* ================= KPI CARDS ================= */}

            <div className="kpi-grid">
                <div className="card">
                    <h3>Total Audit Events</h3>
                    <p>{summary.total_audit_logs || 0}</p>
                </div>

                <div className="card">
                    <h3>Unique Actors</h3>
                    <p>{summary.unique_actors || 0}</p>
                </div>

                <div className="card">
                    <h3>Unique Actions</h3>
                    <p>{summary.unique_actions || 0}</p>
                </div>
            </div>

            {/* ================= ACTION DISTRIBUTION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Action Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={actionStats}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="action" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* ================= RECENT ACTIVITY ================= */}

            <div className="card" style={{ marginTop: 40 }}>
                <h3>Recent Activity</h3>

                {recentActivity.length === 0 ? (
                    <p>No recent activity.</p>
                ) : (
                    recentActivity.map(r => (
                        <p key={r.id}>
                            {r.timestamp} — {r.actor_id} performed {r.action} on {r.entity}
                        </p>
                    ))
                )}
            </div>

            {/* ================= AUDIT TABLE ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Audit Log</h3>

                {logs.length === 0 ? (
                    <p>No audit logs available.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>ID</th>
                                <th>Actor</th>
                                <th>Action</th>
                                <th>Entity</th>
                                <th>Entity ID</th>
                                <th>Timestamp</th>
                            </tr>
                        </thead>
                        <tbody>
                            {logs.map(log => (
                                <tr key={log.id}>
                                    <td>{log.id}</td>
                                    <td>{log.actor_id}</td>
                                    <td>{log.action}</td>
                                    <td>{log.entity}</td>
                                    <td>{log.entity_id}</td>
                                    <td>{log.timestamp}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

        </div>
    );
}
