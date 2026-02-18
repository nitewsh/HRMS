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

    const { region } = useApp();

    const [employees, setEmployees] = useState([]);
    const [editingId, setEditingId] = useState(null);
    const [editData, setEditData] = useState({});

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

    // ================= LOAD DATA =================

    const loadEmployees = useCallback(async () => {
        const res = await axios.get(`${API}/workforce/employees`, {
            params: {
                team: teamFilter || undefined,
                region: region !== "Global" ? region : undefined,
                status: statusFilter || undefined
            }
        });
        setEmployees(res.data);
    }, [teamFilter, statusFilter, region]);

    const loadSummary = useCallback(async () => {
        const res = await axios.get(`${API}/workforce/summary`);
        setSummary(res.data);
    }, []);

    const loadHeadcountChart = useCallback(async () => {
        const res = await axios.get(`${API}/workforce/headcount-by-team`, {
            params: {
                region: region !== "Global" ? region : undefined
            }
        });
        setTeamChart(res.data);
    }, [region]);

    const refreshAll = async () => {
        await Promise.all([
            loadEmployees(),
            loadSummary(),
            loadHeadcountChart()
        ]);
    };

    useEffect(() => {
        refreshAll();
    }, [region]);

    useEffect(() => {
        loadEmployees();
    }, [teamFilter, statusFilter]);

    // ================= ADD =================

    const addEmployee = async () => {
        if (!newEmployee.name || !newEmployee.role) {
            alert("Name and Role required");
            return;
        }

        await axios.post(`${API}/workforce/employees`, null, {
            params: {
                ...newEmployee,
                region: region !== "Global" ? region : newEmployee.region,
                manager_id: newEmployee.manager_id
                    ? parseInt(newEmployee.manager_id)
                    : null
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

        refreshAll();
    };

    // ================= START EDIT =================

    const startEdit = (employee) => {
        setEditingId(employee.id);

        // Only allow editable fields
        setEditData({
            name: employee.name || "",
            role: employee.role || "",
            designation: employee.designation || "",
            team: employee.team || "",
            region: employee.region || "",
            manager_id: employee.manager_id || "",
            status: employee.status || "active"
        });
    };

    const cancelEdit = () => {
        setEditingId(null);
        setEditData({});
    };

    // ================= SAVE EDIT =================

    const saveEdit = async (id) => {

        const payload = {
            ...editData,
            manager_id: editData.manager_id
                ? parseInt(editData.manager_id)
                : null
        };

        await axios.put(`${API}/workforce/employees/${id}`, null, {
            params: payload
        });

        setEditingId(null);
        setEditData({});
        refreshAll();
    };

    // ================= DELETE =================

    const deleteEmployee = async (id) => {
        if (!window.confirm("Delete this employee?")) return;

        await axios.delete(`${API}/workforce/employees/${id}`);
        refreshAll();
    };

    return (
        <div>

            {/* KPI */}
            <div className="kpi-grid">
                <div className="card">
                    <h3>Total Headcount</h3>
                    <p>{summary.total_headcount}</p>
                </div>
                <div className="card">
                    <h3>Active</h3>
                    <p>{summary.active_employees}</p>
                </div>
                <div className="card">
                    <h3>Inactive</h3>
                    <p>{summary.inactive_employees}</p>
                </div>
            </div>

            {/* ADD FORM */}
            <div style={{ marginTop: 30 }}>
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
                    placeholder="Team"
                    value={newEmployee.team}
                    onChange={e => setNewEmployee({ ...newEmployee, team: e.target.value })}
                />

                <button onClick={addEmployee}>
                    Add Employee
                </button>
            </div>

            {/* TABLE */}
            <table style={{ marginTop: 30 }}>
                <thead>
                    <tr>
                        <th>Name</th>
                        <th>Role</th>
                        <th>Designation</th>
                        <th>Team</th>
                        <th>Region</th>
                        <th>Manager ID</th>
                        <th>Status</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {employees.map(e => (
                        <tr key={e.id}>
                            {editingId === e.id ? (
                                <>
                                    <td><input value={editData.name} onChange={ev => setEditData({ ...editData, name: ev.target.value })} /></td>
                                    <td><input value={editData.role} onChange={ev => setEditData({ ...editData, role: ev.target.value })} /></td>
                                    <td><input value={editData.designation} onChange={ev => setEditData({ ...editData, designation: ev.target.value })} /></td>
                                    <td><input value={editData.team} onChange={ev => setEditData({ ...editData, team: ev.target.value })} /></td>
                                    <td><input value={editData.region} onChange={ev => setEditData({ ...editData, region: ev.target.value })} /></td>
                                    <td><input value={editData.manager_id} onChange={ev => setEditData({ ...editData, manager_id: ev.target.value })} /></td>
                                    <td>
                                        <select value={editData.status}
                                            onChange={ev => setEditData({ ...editData, status: ev.target.value })}>
                                            <option value="active">Active</option>
                                            <option value="inactive">Inactive</option>
                                        </select>
                                    </td>
                                    <td>
                                        <button onClick={() => saveEdit(e.id)}>Save</button>
                                        <button onClick={cancelEdit}>Cancel</button>
                                    </td>
                                </>
                            ) : (
                                <>
                                    <td>{e.name}</td>
                                    <td>{e.role}</td>
                                    <td>{e.designation}</td>
                                    <td>{e.team}</td>
                                    <td>{e.region}</td>
                                    <td>{e.manager_id}</td>
                                    <td>{e.status}</td>
                                    <td>
                                        <button onClick={() => startEdit(e)}>Edit</button>
                                        <button onClick={() => deleteEmployee(e.id)} style={{ background: "red", color: "white" }}>
                                            Delete
                                        </button>
                                    </td>
                                </>
                            )}
                        </tr>
                    ))}
                </tbody>
            </table>

            {/* CHART */}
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

        </div>
    );
}
