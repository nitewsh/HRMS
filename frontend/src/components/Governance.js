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

const API = "http://127.0.0.1:8000";

export default function Governance() {

    /* ================= STATE ================= */

    const [logs, setLogs] = useState([]);
    const [summary, setSummary] = useState({});
    const [actionStats, setActionStats] = useState([]);
    const [entityStats, setEntityStats] = useState([]);
    const [recentActivity, setRecentActivity] = useState([]);

    const [page, setPage] = useState(1);
    const [totalRecords, setTotalRecords] = useState(0);

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    const pageSize = 20;

    /* ================= SAFE API ================= */

    const safeGet = async (url, config = {}) => {
        try {
            const res = await axios.get(url, config);
            return res.data;
        } catch (err) {
            console.error("Governance API error:", err);
            setError("Failed to connect to backend.");
            return null;
        }
    };

    /* ================= LOADERS ================= */

    const loadAuditLogs = useCallback(async () => {
        setLoading(true);

        const data = await safeGet(`${API}/governance/audit-logs`, {
            params: {
                page,
                page_size: pageSize
            }
        });

        if (data) {
            setLogs(data.data || []);
            setTotalRecords(data.total_records || 0);
        } else {
            setLogs([]);
        }

        setLoading(false);
    }, [page]);

    const loadSummary = useCallback(async () => {
        const data = await safeGet(`${API}/governance/summary`);
        if (data) setSummary(data);
    }, []);

    const loadActionDistribution = useCallback(async () => {
        const data = await safeGet(`${API}/governance/action-distribution`);
        if (Array.isArray(data)) setActionStats(data);
    }, []);

    const loadEntityDistribution = useCallback(async () => {
        const data = await safeGet(`${API}/governance/entity-distribution`);
        if (Array.isArray(data)) setEntityStats(data);
    }, []);

    const loadRecentActivity = useCallback(async () => {
        const data = await safeGet(`${API}/governance/recent`);
        if (Array.isArray(data)) setRecentActivity(data);
    }, []);

    const refreshAll = async () => {
        await Promise.all([
            loadAuditLogs(),
            loadSummary(),
            loadActionDistribution(),
            loadEntityDistribution(),
            loadRecentActivity()
        ]);
    };

    /* ================= INITIAL LOAD ================= */

    useEffect(() => {
        refreshAll();
    }, [page]);

    /* ================= PAGINATION ================= */

    const totalPages = Math.ceil(totalRecords / pageSize);

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Loading Governance Data...</p>}

            {/* ================= KPI CARDS ================= */}

            <div className="kpi-grid">
                <div className="card">
                    <h3>Total Audit Events</h3>
                    <p>{summary.total_audit_events || 0}</p>
                </div>

                <div className="card">
                    <h3>Unique Actors</h3>
                    <p>{summary.unique_actors || 0}</p>
                </div>

                <div className="card">
                    <h3>Unique Entities</h3>
                    <p>{summary.unique_entities || 0}</p>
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

            {/* ================= ENTITY DISTRIBUTION ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Entity Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={entityStats}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="entity" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#16a34a" />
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
                        <p key={r.log_id}>
                            {r.timestamp} — Actor {r.actor_id} performed {r.action} on {r.entity}
                        </p>
                    ))
                )}
            </div>

            {/* ================= AUDIT TABLE ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Audit Log (Paginated)</h3>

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
                                <tr key={log.log_id}>
                                    <td>{log.log_id}</td>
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

                {/* Pagination Controls */}
                <div style={{ marginTop: 20 }}>
                    <button
                        disabled={page <= 1}
                        onClick={() => setPage(page - 1)}
                    >
                        Previous
                    </button>

                    <span style={{ margin: "0 15px" }}>
                        Page {page} of {totalPages || 1}
                    </span>

                    <button
                        disabled={page >= totalPages}
                        onClick={() => setPage(page + 1)}
                    >
                        Next
                    </button>
                </div>
            </div>

        </div>
    );
}
