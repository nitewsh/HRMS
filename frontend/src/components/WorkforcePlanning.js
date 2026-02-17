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
import { useApp } from "../context/AppContext";

const API = "http://127.0.0.1:8000";

export default function WorkforcePlanning() {

    /* ================= GLOBAL CONTEXT ================= */

    const { region } = useApp(); // 🔥 Global Region Control

    /* ================= STATE ================= */

    const [employees, setEmployees] = useState([]);
    const [summary, setSummary] = useState({
        total_headcount: 0,
        active_employees: 0,
        inactive_employees: 0
    });
    const [teamChart, setTeamChart] = useState([]);

    const [teamFilter, setTeamFilter] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [newEmployee, setNewEmployee] = useState({
        name: "",
        role: "",
        designation: "",
        team: "",
        region: "",
        manager_id: ""
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    /* ================= SAFE FETCH ================= */

    const safeGet = async (url, config = {}) => {
        try {
            const res = await axios.get(url, config);
            return res.data;
        } catch (err) {
            console.error("API error:", err);
            setError("Backend connection failed.");
            return null;
        }
    };

    /* ================= LOAD FUNCTIONS ================= */

    const loadEmployees = useCallback(async () => {
        const data = await safeGet(`${API}/workforce/employees`, {
            params: {
                team: teamFilter || undefined,
                region: region !== "Global" ? region : undefined,
                status: statusFilter || undefined
            }
        });

        setEmployees(Array.isArray(data) ? data : []);
    }, [teamFilter, statusFilter, region]);

    const loadSummary = useCallback(async () => {
        const data = await safeGet(`${API}/workforce/summary`);
        if (data) setSummary(data);
    }, []);

    const loadHeadcountChart = useCallback(async () => {
        const data = await safeGet(`${API}/workforce/headcount-by-team`, {
            params: {
                region: region !== "Global" ? region : undefined
            }
        });
        setTeamChart(Array.isArray(data) ? data : []);
    }, [region]);

    const refreshAll = async () => {
        setLoading(true);
        await Promise.all([
            loadEmployees(),
            loadSummary(),
            loadHeadcountChart()
        ]);
        setLoading(false);
    };

    /* ================= INITIAL LOAD ================= */

    useEffect(() => {
        refreshAll();
    }, [region]); // 🔥 reload when region changes

    /* ================= FILTER TRIGGER ================= */

    useEffect(() => {
        loadEmployees();
    }, [teamFilter, statusFilter, region]);

    /* ================= CRUD ================= */

    const addEmployee = async () => {
        try {
            if (!newEmployee.name || !newEmployee.role) {
                alert("Name and Role are required.");
                return;
            }

            await axios.post(`${API}/workforce/add`, null, {
                params: {
                    ...newEmployee,
                    region: region !== "Global" ? region : newEmployee.region,
                    manager_id: newEmployee.manager_id || null
                }
            });

            setNewEmployee({
                name: "",
                role: "",
                designation: "",
                team: "",
                region: "",
                manager_id: ""
            });

            await refreshAll();

        } catch (err) {
            console.error("Add employee failed:", err);
            alert("Failed to add employee.");
        }
    };

    const updateEmployee = async (id, field, value) => {
        try {
            await axios.put(`${API}/workforce/update/${id}`, null, {
                params: { [field]: value }
            });

            await refreshAll();
        } catch (err) {
            console.error("Update employee failed:", err);
        }
    };

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Loading workforce data...</p>}

            {/* ================= KPI CARDS ================= */}
            <div className="kpi-grid">
                <div className="card">
                    <h3>Total Headcount</h3>
                    <p>{summary.total_headcount}</p>
                </div>
                <div className="card">
                    <h3>Active Employees</h3>
                    <p>{summary.active_employees}</p>
                </div>
                <div className="card">
                    <h3>Inactive Employees</h3>
                    <p>{summary.inactive_employees}</p>
                </div>
            </div>

            {/* ================= FILTERS ================= */}
            <div className="filter-row" style={{ marginTop: 30 }}>
                <input
                    placeholder="Filter by Team"
                    value={teamFilter}
                    onChange={e => setTeamFilter(e.target.value)}
                />

                <select
                    value={statusFilter}
                    onChange={e => setStatusFilter(e.target.value)}
                >
                    <option value="">All Status</option>
                    <option value="active">Active</option>
                    <option value="inactive">Inactive</option>
                </select>

                <div style={{ fontWeight: "bold" }}>
                    Region: {region}
                </div>
            </div>

            {/* ================= EMPLOYEE TABLE ================= */}
            <div style={{ marginTop: 30 }}>
                {employees.length === 0 ? (
                    <p>No employees found.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Name</th>
                                <th>Role</th>
                                <th>Designation</th>
                                <th>Team</th>
                                <th>Region</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {employees.map(e => (
                                <tr key={e.id}>
                                    <td>{e.name}</td>
                                    <td>{e.role}</td>

                                    <td>
                                        <input
                                            defaultValue={e.designation}
                                            onBlur={ev =>
                                                updateEmployee(e.id, "designation", ev.target.value)
                                            }
                                        />
                                    </td>

                                    <td>
                                        <input
                                            defaultValue={e.team}
                                            onBlur={ev =>
                                                updateEmployee(e.id, "team", ev.target.value)
                                            }
                                        />
                                    </td>

                                    <td>{e.region}</td>

                                    <td>
                                        <select
                                            value={e.status}
                                            onChange={ev =>
                                                updateEmployee(e.id, "status", ev.target.value)
                                            }
                                        >
                                            <option value="active">Active</option>
                                            <option value="inactive">Inactive</option>
                                        </select>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            {/* ================= ADD EMPLOYEE ================= */}
            <div className="card" style={{ marginTop: 40 }}>
                <h3>Add Employee</h3>

                <input
                    placeholder="Name"
                    value={newEmployee.name}
                    onChange={e => setNewEmployee({ ...newEmployee, name: e.target.value })}
                />

                <input
                    placeholder="Role"
                    value={newEmployee.role}
                    onChange={e => setNewEmployee({ ...newEmployee, role: e.target.value })}
                />

                <input
                    placeholder="Designation"
                    value={newEmployee.designation}
                    onChange={e => setNewEmployee({ ...newEmployee, designation: e.target.value })}
                />

                <input
                    placeholder="Team"
                    value={newEmployee.team}
                    onChange={e => setNewEmployee({ ...newEmployee, team: e.target.value })}
                />

                {region === "Global" && (
                    <input
                        placeholder="Region"
                        value={newEmployee.region}
                        onChange={e => setNewEmployee({ ...newEmployee, region: e.target.value })}
                    />
                )}

                <input
                    placeholder="Manager ID"
                    value={newEmployee.manager_id}
                    onChange={e => setNewEmployee({ ...newEmployee, manager_id: e.target.value })}
                />

                <button onClick={addEmployee}>Add Employee</button>
            </div>

            {/* ================= HEADCOUNT CHART ================= */}
            <div style={{ marginTop: 50 }}>
                <h3>Headcount by Team</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={teamChart}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="team" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            <button onClick={() => window.print()} style={{ marginTop: 20 }}>
                Export Snapshot
            </button>

        </div>
    );
}
