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

const API = "http://127.0.0.1:8002";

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

    /* ================= SAFE GET ================= */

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

        // FIX: Backend returns raw array
        if (Array.isArray(data)) {
            setAttendance(data);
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
        await Promise.all([
            loadAttendance(),
            loadAbsenteeism(),
            loadStatusDistribution(),
            loadAverageHours(),
            loadTeamAbsenteeism(),
            loadMonthlyTrend()
        ]);
    };

    useEffect(() => {
        refreshAll();
    }, []);

    useEffect(() => {
        loadAttendance();
    }, [employeeFilter, statusFilter]);

    /* ================= DATE CONVERSION ================= */

    const convertToISO = (dateString) => {
        if (!dateString) return "";

        if (/^\d{4}-\d{2}-\d{2}$/.test(dateString)) {
            return dateString;
        }

        if (/^\d{2}-\d{2}-\d{4}$/.test(dateString)) {
            const [day, month, year] = dateString.split("-");
            return `${year}-${month}-${day}`;
        }

        return dateString;
    };

    /* ================= MARK ATTENDANCE ================= */

    const markAttendance = async () => {

        if (!attendanceForm.employee_id || !attendanceForm.date || !attendanceForm.status) {
            alert("Please fill required fields.");
            return;
        }

        try {
            setLoading(true);

            const isoDate = convertToISO(attendanceForm.date);

            const payload = {
                employee_id: parseInt(attendanceForm.employee_id),
                date: isoDate,
                status: attendanceForm.status.toLowerCase(),
                hours_worked: attendanceForm.hours_worked
                    ? parseFloat(attendanceForm.hours_worked)
                    : 0
            };

            await axios.post(`${API}/hrops/mark-attendance`, payload);

            setAttendanceForm({
                employee_id: "",
                date: "",
                status: "",
                hours_worked: ""
            });

            // Immediate reload
            await refreshAll();

        } catch (err) {
            console.error(err.response?.data || err);
            alert(err.response?.data?.detail || "Error marking attendance.");
        } finally {
            setLoading(false);
        }
    };

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Updating HR Operations...</p>}

            {/* KPI Cards */}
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

            {/* Filters */}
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

            {/* Mark Attendance */}
            <div className="card" style={{ marginTop: 30 }}>
                <h3>Mark Attendance</h3>

                <input
                    type="number"
                    placeholder="Employee ID"
                    value={attendanceForm.employee_id}
                    onChange={e =>
                        setAttendanceForm({ ...attendanceForm, employee_id: e.target.value })
                    }
                />

                <input
                    type="text"
                    placeholder="DD-MM-YYYY or YYYY-MM-DD"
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

            {/* Attendance Table */}
            <div style={{ marginTop: 40 }}>
                <h3>Attendance Records</h3>

                {attendance.length === 0 ? (
                    <p>No records found.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Employee</th>
                                <th>Date</th>
                                <th>Status</th>
                                <th>Hours</th>
                            </tr>
                        </thead>
                        <tbody>
                            {attendance.map(record => (
                                <tr key={record.id}>
                                    <td>{record.employee_id}</td>
                                    <td>{new Date(record.date).toLocaleDateString()}</td>
                                    <td>{record.status}</td>
                                    <td>{record.hours_worked}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            {/* Charts */}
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
