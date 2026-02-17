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

export default function PerformanceTalent() {

    /* ================= STATE ================= */

    const [reviews, setReviews] = useState([]);
    const [distribution, setDistribution] = useState([]);
    const [summary, setSummary] = useState({
        total_reviews: 0,
        average_rating: 0,
        employees_reviewed: 0
    });
    const [topPerformers, setTopPerformers] = useState([]);
    const [lowPerformers, setLowPerformers] = useState([]);
    const [avgByEmployee, setAvgByEmployee] = useState([]);

    const [employeeFilter, setEmployeeFilter] = useState("");
    const [cycleFilter, setCycleFilter] = useState("");

    const [newReview, setNewReview] = useState({
        employee_id: "",
        reviewer_id: "",
        rating: "",
        comment: "",
        review_cycle: ""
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

    const safeArray = (data) => Array.isArray(data) ? data : [];
    const safeObject = (data) => data && typeof data === "object" ? data : {};

    /* ================= LOADERS ================= */

    const loadReviews = useCallback(async () => {
        const data = await safeGet(`${API}/performance/reviews`, {
            params: {
                employee_id: employeeFilter || undefined,
                review_cycle: cycleFilter || undefined
            }
        });
        setReviews(safeArray(data));
    }, [employeeFilter, cycleFilter]);

    const loadDistribution = useCallback(async () => {
        const data = await safeGet(`${API}/performance/distribution`);
        if (!data) return;

        if (Array.isArray(data)) {
            setDistribution(data);
        } else {
            const formatted = Object.entries(data).map(([rating, count]) => ({
                rating: parseInt(rating),
                count
            }));
            setDistribution(formatted);
        }
    }, []);

    const loadSummary = useCallback(async () => {
        const data = await safeGet(`${API}/performance/summary`);
        if (data) setSummary(safeObject(data));
    }, []);

    const loadTopPerformers = useCallback(async () => {
        const data = await safeGet(`${API}/performance/top-performers`);
        setTopPerformers(safeArray(data));
    }, []);

    const loadLowPerformers = useCallback(async () => {
        const data = await safeGet(`${API}/performance/low-performers`);
        setLowPerformers(safeArray(data));
    }, []);

    const loadAverageByEmployee = useCallback(async () => {
        const data = await safeGet(`${API}/performance/average-by-employee`);
        setAvgByEmployee(safeArray(data));
    }, []);

    const refreshAll = async () => {
        setLoading(true);
        await Promise.all([
            loadReviews(),
            loadDistribution(),
            loadSummary(),
            loadTopPerformers(),
            loadLowPerformers(),
            loadAverageByEmployee()
        ]);
        setLoading(false);
    };

    /* ================= INITIAL LOAD ================= */

    useEffect(() => {
        refreshAll();
    }, []);

    useEffect(() => {
        loadReviews();
    }, [employeeFilter, cycleFilter]);

    /* ================= ADD REVIEW ================= */

    const addReview = async () => {

        if (
            !newReview.employee_id ||
            !newReview.reviewer_id ||
            !newReview.rating ||
            !newReview.review_cycle
        ) {
            alert("Please fill all required fields.");
            return;
        }

        try {
            setLoading(true);

            const formData = new FormData();
            formData.append("employee_id", parseInt(newReview.employee_id));
            formData.append("reviewer_id", parseInt(newReview.reviewer_id));
            formData.append("rating", parseFloat(newReview.rating));
            formData.append("comment", newReview.comment);
            formData.append("review_cycle", newReview.review_cycle);

            await axios.post(`${API}/performance/review`, formData);

            setNewReview({
                employee_id: "",
                reviewer_id: "",
                rating: "",
                comment: "",
                review_cycle: ""
            });

            await refreshAll();

            alert("Review added successfully.");

        } catch (err) {
            console.error(err);
            alert("Error adding review.");
        } finally {
            setLoading(false);
        }
    };

    /* ================= UI ================= */

    return (
        <div>

            {error && <p style={{ color: "red" }}>{error}</p>}
            {loading && <p>Loading performance analytics...</p>}

            {/* KPI CARDS */}
            <div className="kpi-grid">
                <div className="card">
                    <h3>Total Reviews</h3>
                    <p>{summary.total_reviews}</p>
                </div>
                <div className="card">
                    <h3>Average Rating</h3>
                    <p>{summary.average_rating}</p>
                </div>
                <div className="card">
                    <h3>Employees Reviewed</h3>
                    <p>{summary.employees_reviewed}</p>
                </div>
            </div>

            {/* FILTERS */}
            <div className="filter-row" style={{ marginTop: 30 }}>
                <input
                    placeholder="Filter by Employee ID"
                    value={employeeFilter}
                    onChange={e => setEmployeeFilter(e.target.value)}
                />
                <input
                    placeholder="Filter by Review Cycle"
                    value={cycleFilter}
                    onChange={e => setCycleFilter(e.target.value)}
                />
            </div>

            {/* REVIEW TABLE */}
            <div style={{ marginTop: 30 }}>
                {reviews.length === 0 ? (
                    <p>No reviews found.</p>
                ) : (
                    <table>
                        <thead>
                            <tr>
                                <th>Employee</th>
                                <th>Reviewer</th>
                                <th>Rating</th>
                                <th>Cycle</th>
                                <th>Comment</th>
                            </tr>
                        </thead>
                        <tbody>
                            {reviews.map(r => (
                                <tr key={r.review_id}>
                                    <td>{r.employee_id}</td>
                                    <td>{r.reviewer_id}</td>
                                    <td>{r.rating}</td>
                                    <td>{r.review_cycle}</td>
                                    <td>{r.comment}</td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                )}
            </div>

            {/* ADD REVIEW */}
            <div className="card" style={{ marginTop: 40 }}>
                <h3>Add Review</h3>

                {Object.keys(newReview).map(field => (
                    field !== "comment" ? (
                        <input
                            key={field}
                            type={field === "rating" ? "number" : "text"}
                            min={field === "rating" ? 1 : undefined}
                            max={field === "rating" ? 5 : undefined}
                            placeholder={field.replace("_", " ").toUpperCase()}
                            value={newReview[field]}
                            onChange={e =>
                                setNewReview({
                                    ...newReview,
                                    [field]: e.target.value
                                })
                            }
                        />
                    ) : (
                        <textarea
                            key={field}
                            placeholder="COMMENT"
                            value={newReview.comment}
                            onChange={e =>
                                setNewReview({
                                    ...newReview,
                                    comment: e.target.value
                                })
                            }
                        />
                    )
                ))}

                <button onClick={addReview} disabled={loading}>
                    {loading ? "Submitting..." : "Add Review"}
                </button>
            </div>

            {/* DISTRIBUTION CHART */}
            <div style={{ marginTop: 50 }}>
                <h3>Rating Distribution</h3>
                <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={distribution}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="rating" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="count" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            </div>

            {/* TOP PERFORMERS */}
            <div className="card" style={{ marginTop: 40 }}>
                <h3>Top Performers</h3>
                {topPerformers.length === 0
                    ? <p>No data</p>
                    : topPerformers.map(t => (
                        <p key={t.employee_id}>
                            Employee {t.employee_id} — ⭐ {t.average_rating}
                        </p>
                    ))
                }
            </div>

            {/* LOW PERFORMERS */}
            <div className="card" style={{ marginTop: 20 }}>
                <h3>Low Performers</h3>
                {lowPerformers.length === 0
                    ? <p>No data</p>
                    : lowPerformers.map(l => (
                        <p key={l.employee_id}>
                            Employee {l.employee_id} — ⚠ {l.average_rating}
                        </p>
                    ))
                }
            </div>

            {/* AVG PER EMPLOYEE */}
            <div className="card" style={{ marginTop: 20 }}>
                <h3>Average Rating by Employee</h3>
                {avgByEmployee.length === 0
                    ? <p>No data</p>
                    : avgByEmployee.map(a => (
                        <p key={a.employee_id}>
                            Employee {a.employee_id} — {a.average_rating}
                        </p>
                    ))
                }
            </div>

        </div>
    );
}
