import React, { useState, useEffect, useCallback } from "react";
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

export default function HROperations() {

    /* ================= STATE ================= */

    const [attendance, setAttendance] = useState([]);
    const [attendanceStats, setAttendanceStats] = useState([]);
    const [absenteeism, setAbsenteeism] = useState(0);
    const [averageHours, setAverageHours] = useState(0);
    const [teamAbsenteeism, setTeamAbsenteeism] = useState([]);
    const [monthlyTrend, setMonthlyTrend] = useState([]);

    const [employeeFilter, setEmployeeFilter] = useState("");
    const [statusFilter, setStatusFilter] = useState("");

    const [attendanceForm, setAttendanceForm] = useState({
        employee_id: "",
        date: "",
        status: "",
        hours_worked: ""
    });

    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");

    /* ================= SAFE API ================= */

    const safeGet = async (url, config = {}) => {
        try {
            const res = await axios.get(url, config);
            return res.data;
        } catch (err) {
            console.error("API Error:", err);
            setError("Backend connection failed.");
            return null;
        }
    };

    /* ================= LOADERS ================= */

    const loadAttendance = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/attendance`, {
            params: {
                employee_id: employeeFilter || undefined,
                status: statusFilter || undefined
            }
        });

        if (data?.data) {
            setAttendance(data.data);
        } else {
            setAttendance([]);
        }
    }, [employeeFilter, statusFilter]);

    const loadAbsenteeism = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/absenteeism-rate`);
        if (data) setAbsenteeism(data.absenteeism_rate || 0);
    }, []);

    const loadStatusDistribution = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/status-distribution`);
        if (Array.isArray(data)) setAttendanceStats(data);
    }, []);

    const loadAverageHours = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/average-hours`);
        if (data) setAverageHours(data.average_hours_worked || 0);
    }, []);

    const loadTeamAbsenteeism = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/team-absenteeism`);
        if (Array.isArray(data)) setTeamAbsenteeism(data);
    }, []);

    const loadMonthlyTrend = useCallback(async () => {
        const data = await safeGet(`${API}/hrops/monthly-trend`);
        if (Array.isArray(data)) setMonthlyTrend(data);
    }, []);

    const refreshAll = async () => {
        setLoading(true);
        await Promise.all([
            loadAttendance(),
            loadAbsenteeism(),
            loadStatusDistribution(),
            loadAverageHours(),
            loadTeamAbsenteeism(),
            loadMonthlyTrend()
        ]);
        setLoading(false);
    };

    /* ================= INITIAL LOAD ================= */

    useEffect(() => {
        refreshAll();
    }, []);

    useEffect(() => {
        loadAttendance();
    }, [employeeFilter, statusFilter]);

    /* ================= MARK ATTENDANCE ================= */

    const markAttendance = async () => {

        if (
            !attendanceForm.employee_id ||
            !attendanceForm.date ||
            !attendanceForm.status
        ) {
            alert("Please fill required fields.");
            return;
        }

        try {
            setLoading(true);

            const formData = new FormData();
            formData.append("employee_id", parseInt(attendanceForm.employee_id));
            formData.append("date", attendanceForm.date);
            formData.append("status", attendanceForm.status);
            formData.append(
                "hours_worked",
                attendanceForm.hours_worked
                    ? parseFloat(attendanceForm.hours_worked)
                    : 0
            );

            await axios.post(`${API}/hrops/mark-attendance`, formData);

            setAttendanceForm({
                employee_id: "",
                date: "",
                status: "",
                hours_worked: ""
            });

            await refreshAll();

            alert("Attendance recorded successfully.");

        } catch (err) {
            console.error(err);
            alert("Error marking attendance.");
        } finally {
            setLoading(false);
        }
    };

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Loading HR operations data...</p>}

            {/* ================= KPI CARDS ================= */}

            <div className="kpi-grid">
                <div className="card">
                    <h3>Absenteeism Rate</h3>
                    <p>{absenteeism}%</p>
                </div>

                <div className="card">
                    <h3>Average Work Hours</h3>
                    <p>{averageHours}</p>
                </div>

                <div className="card">
                    <h3>Total Attendance Records</h3>
                    <p>{attendance.length}</p>
                </div>
            </div>

            {/* ================= FILTERS ================= */}

            <div className="filter-row" style={{ marginTop: 30 }}>
                <input
                    placeholder="Filter by Employee ID"
                    value={employeeFilter}
                    onChange={e => setEmployeeFilter(e.target.value)}
                />

                <select
                    value={statusFilter}
                    onChange={e => setStatusFilter(e.target.value)}
                >
                    <option value="">All Status</option>
                    <option value="Present">Present</option>
                    <option value="Absent">Absent</option>
                    <option value="WFH">WFH</option>
                    <option value="Leave">Leave</option>
                </select>
            </div>

            {/* ================= MARK ATTENDANCE ================= */}

            <div className="card" style={{ marginTop: 30 }}>
                <h3>Mark Attendance</h3>

                <input
                    placeholder="Employee ID"
                    value={attendanceForm.employee_id}
                    onChange={e =>
                        setAttendanceForm({ ...attendanceForm, employee_id: e.target.value })
                    }
                />

                <input
                    type="date"
                    value={attendanceForm.date}
                    onChange={e =>
                        setAttendanceForm({ ...attendanceForm, date: e.target.value })
                    }
                />

                <select
                    value={attendanceForm.status}
                    onChange={e =>
                        setAttendanceForm({ ...attendanceForm, status: e.target.value })
                    }
                >
                    <option value="">Select Status</option>
                    <option value="Present">Present</option>
                    <option value="Absent">Absent</option>
                    <option value="WFH">WFH</option>
                    <option value="Leave">Leave</option>
                </select>

                <input
                    type="number"
                    placeholder="Hours Worked"
                    value={attendanceForm.hours_worked}
                    onChange={e =>
                        setAttendanceForm({ ...attendanceForm, hours_worked: e.target.value })
                    }
                />

                <button onClick={markAttendance} disabled={loading}>
                    {loading ? "Submitting..." : "Submit"}
                </button>
            </div>

            {/* ================= ATTENDANCE TABLE ================= */}

            <div style={{ marginTop: 40 }}>
                <h3>Attendance Records</h3>

                {attendance.length === 0 ? (
                    <p>No records found.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Status</th>
                                <th>Hours</th>
                            </tr>
                        </thead>
                        <tbody>
                            {attendance.map(record => (
                                <tr key={record.id}>
                                    <td>{record.date}</td>
                                    <td>{record.status}</td>
                                    <td>{record.hours_worked}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            {/* ================= STATUS DISTRIBUTION ================= */}

            <div style={{ marginTop: 50 }}>
                <h3>Status Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={attendanceStats}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="status" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* ================= TEAM ABSENTEEISM ================= */}

            <div style={{ marginTop: 50 }}>
                <h3>Team Absenteeism</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={teamAbsenteeism}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="team" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="absenteeism_rate" fill="#ef4444" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* ================= MONTHLY TREND ================= */}

            <div style={{ marginTop: 50 }}>
                <h3>Monthly Attendance Trend</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={monthlyTrend}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="month" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="records" fill="#10b981" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

        </div>
    );
}
