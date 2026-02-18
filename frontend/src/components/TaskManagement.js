import React, { useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

export default function TaskManagement() {

    /* ================= ROLE ================= */
    const [role, setRole] = useState("HR");

    /* ================= COMMON ================= */
    const [managerId, setManagerId] = useState("");
    const [employeeId, setEmployeeId] = useState("");
    const [tasks, setTasks] = useState([]);
    const [loading, setLoading] = useState(false);

    /* ================= HR STATE ================= */
    const [newTask, setNewTask] = useState({
        employee_id: "",
        manager_id: "",
        description: ""
    });

    /* ================= PER TASK STATE ================= */
    const [managerInputs, setManagerInputs] = useState({});
    const [employeeComments, setEmployeeComments] = useState({});

    /* ================= SAFE FETCH ================= */

    const safeGet = async (url) => {
        try {
            const res = await axios.get(url);
            return Array.isArray(res.data) ? res.data : [];
        } catch (err) {
            console.error("Task API error:", err);
            return [];
        }
    };

    /* ================= CREATE TASK ================= */

    const createTask = async () => {
        if (!newTask.employee_id || !newTask.manager_id || !newTask.description) {
            alert("Fill all fields");
            return;
        }

        try {
            setLoading(true);

            await axios.post(`${API}/tasks/create`, null, {
                params: {
                    employee_id: parseInt(newTask.employee_id),
                    manager_id: parseInt(newTask.manager_id),
                    description: newTask.description
                }
            });

            alert("Task Created Successfully");

            setNewTask({
                employee_id: "",
                manager_id: "",
                description: ""
            });

        } catch (err) {
            console.error(err);
            alert("Error creating task");
        } finally {
            setLoading(false);
        }
    };

    /* ================= LOAD TASKS ================= */

    const loadManagerTasks = async () => {
        if (!managerId) return;
        setLoading(true);
        const data = await safeGet(`${API}/tasks/manager/${managerId}`);
        setTasks(data);
        setLoading(false);
    };

    const loadEmployeeTasks = async () => {
        if (!employeeId) return;
        setLoading(true);
        const data = await safeGet(`${API}/tasks/employee/${employeeId}`);
        setTasks(data);
        setLoading(false);
    };

    /* ================= MANAGER REVIEW ================= */

    const submitManagerReview = async (taskId) => {

        const data = managerInputs[taskId];

        if (!data?.rating) {
            alert("Rating required");
            return;
        }

        if (data.rating < 1 || data.rating > 5) {
            alert("Rating must be between 1 and 5");
            return;
        }

        try {
            setLoading(true);

            await axios.put(`${API}/tasks/manager-review/${taskId}`, null, {
                params: {
                    rating: parseInt(data.rating),
                    comment: data.comment || ""
                }
            });

            alert("Review submitted");
            loadManagerTasks();

        } catch (err) {
            alert(err.response?.data?.detail || "Error submitting review");
        } finally {
            setLoading(false);
        }
    };

    /* ================= EMPLOYEE COMMENT ================= */

    const submitEmployeeComment = async (taskId) => {

        const comment = employeeComments[taskId];

        if (!comment) {
            alert("Comment required");
            return;
        }

        try {
            setLoading(true);

            await axios.put(`${API}/tasks/employee-comment/${taskId}`, null, {
                params: { comment }
            });

            alert("Comment submitted");
            loadEmployeeTasks();

        } catch (err) {
            alert(err.response?.data?.detail || "Error submitting comment");
        } finally {
            setLoading(false);
        }
    };

    /* ================= UI ================= */

    return (
        <div>

            <h2>HR Task Management</h2>

            {/* ================= ROLE SELECTOR ================= */}

            <div className="card">
                <h3>Select Role</h3>
                <select value={role} onChange={(e) => setRole(e.target.value)}>
                    <option value="HR">HR</option>
                    <option value="Manager">Manager</option>
                    <option value="Employee">Employee</option>
                </select>
            </div>

            {loading && <p>Processing...</p>}

            {/* ================= HR PANEL ================= */}

            {role === "HR" && (
                <div className="card" style={{ marginTop: 20 }}>
                    <h3>Create Task</h3>

                    <input
                        placeholder="Employee ID"
                        value={newTask.employee_id}
                        onChange={e =>
                            setNewTask({ ...newTask, employee_id: e.target.value })
                        }
                    />

                    <input
                        placeholder="Manager ID"
                        value={newTask.manager_id}
                        onChange={e =>
                            setNewTask({ ...newTask, manager_id: e.target.value })
                        }
                    />

                    <input
                        placeholder="Task Description"
                        value={newTask.description}
                        onChange={e =>
                            setNewTask({ ...newTask, description: e.target.value })
                        }
                    />

                    <button onClick={createTask} disabled={loading}>
                        Create Task
                    </button>
                </div>
            )}

            {/* ================= MANAGER PANEL ================= */}

            {role === "Manager" && (
                <div className="card" style={{ marginTop: 20 }}>
                    <h3>Manager Panel</h3>

                    <input
                        placeholder="Manager ID"
                        value={managerId}
                        onChange={e => setManagerId(e.target.value)}
                    />

                    <button onClick={loadManagerTasks}>Load Tasks</button>

                    {tasks.length === 0 ? (
                        <p>No tasks found.</p>
                    ) : (
                        <table style={{ marginTop: 15 }}>
                            <thead>
                                <tr>
                                    <th>Description</th>
                                    <th>Status</th>
                                    <th>Employee Comment</th>
                                    <th>Rating</th>
                                    <th>Manager Comment</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {tasks.map(t => (
                                    <tr key={t.id}>
                                        <td>{t.description}</td>
                                        <td>{t.status}</td>
                                        <td>{t.employee_comment || "-"}</td>

                                        <td>
                                            {t.status === "reviewed" ? (
                                                t.rating
                                            ) : (
                                                <input
                                                    type="number"
                                                    min="1"
                                                    max="5"
                                                    value={managerInputs[t.id]?.rating || ""}
                                                    onChange={e =>
                                                        setManagerInputs({
                                                            ...managerInputs,
                                                            [t.id]: {
                                                                ...managerInputs[t.id],
                                                                rating: e.target.value
                                                            }
                                                        })
                                                    }
                                                />
                                            )}
                                        </td>

                                        <td>
                                            {t.status === "reviewed" ? (
                                                t.manager_comment || "-"
                                            ) : (
                                                <input
                                                    value={managerInputs[t.id]?.comment || ""}
                                                    onChange={e =>
                                                        setManagerInputs({
                                                            ...managerInputs,
                                                            [t.id]: {
                                                                ...managerInputs[t.id],
                                                                comment: e.target.value
                                                            }
                                                        })
                                                    }
                                                />
                                            )}
                                        </td>

                                        <td>
                                            {t.status !== "reviewed" && (
                                                <button onClick={() => submitManagerReview(t.id)}>
                                                    Submit
                                                </button>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </div>
            )}

            {/* ================= EMPLOYEE PANEL ================= */}

            {role === "Employee" && (
                <div className="card" style={{ marginTop: 20 }}>
                    <h3>Employee Panel</h3>

                    <input
                        placeholder="Employee ID"
                        value={employeeId}
                        onChange={e => setEmployeeId(e.target.value)}
                    />

                    <button onClick={loadEmployeeTasks}>Load Tasks</button>

                    {tasks.length === 0 ? (
                        <p>No tasks found.</p>
                    ) : (
                        <table style={{ marginTop: 15 }}>
                            <thead>
                                <tr>
                                    <th>Description</th>
                                    <th>Status</th>
                                    <th>Manager Rating</th>
                                    <th>Manager Comment</th>
                                    <th>Your Comment</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                {tasks.map(t => (
                                    <tr key={t.id}>
                                        <td>{t.description}</td>
                                        <td>{t.status}</td>
                                        <td>{t.rating || "-"}</td>
                                        <td>{t.manager_comment || "-"}</td>

                                        <td>
                                            {t.status === "reviewed" ? (
                                                t.employee_comment || "-"
                                            ) : (
                                                <input
                                                    value={employeeComments[t.id] || ""}
                                                    onChange={e =>
                                                        setEmployeeComments({
                                                            ...employeeComments,
                                                            [t.id]: e.target.value
                                                        })
                                                    }
                                                />
                                            )}
                                        </td>

                                        <td>
                                            {t.status !== "reviewed" && (
                                                <button onClick={() => submitEmployeeComment(t.id)}>
                                                    Submit
                                                </button>
                                            )}
                                        </td>
                                    </tr>
                                ))}
                            </tbody>
                        </table>
                    )}
                </div>
            )}

        </div>
    );
}
