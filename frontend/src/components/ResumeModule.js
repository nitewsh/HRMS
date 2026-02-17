import React, { useState } from "react";
import axios from "axios";
import {
    BarChart,
    Bar,
    XAxis,
    YAxis,
    Tooltip,
    ResponsiveContainer
} from "recharts";

const API = "http://127.0.0.1:8000/resume";

export default function ResumeModule() {

    const [jd, setJd] = useState("");
    const [path, setPath] = useState("");
    const [results, setResults] = useState([]);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState("");
    const [minScore, setMinScore] = useState(0);

    const [requiredQual, setRequiredQual] = useState("");
    const [requiredExp, setRequiredExp] = useState("");

    // 🔥 NEW CHECKBOX STATES
    const [considerQualification, setConsiderQualification] = useState(false);
    const [considerExperience, setConsiderExperience] = useState(false);

    // ================= ANALYZE =================
    const analyze = async () => {
        try {
            setLoading(true);
            setError("");

            const f = new FormData();
            f.append("jd", jd);
            f.append("folder_path", path);
            f.append("required_qualification", requiredQual || "");
            f.append("required_experience", requiredExp || 0);

            // 🔥 SEND CHECKBOX FLAGS
            f.append("consider_qualification", considerQualification);
            f.append("consider_experience", considerExperience);

            const res = await axios.post(`${API}/analyze`, f);
            setResults(res.data);

        } catch (err) {
            setError("Error analyzing resumes. Check backend.");
        } finally {
            setLoading(false);
        }
    };

    const filtered = results.filter(r => r.final_score >= minScore);

    // ================= VERDICT COLOR =================
    const verdictColor = (verdict) => {
        switch (verdict) {
            case "Strong Fit": return "#16a34a";
            case "Potential": return "#2563eb";
            case "Weak Fit": return "#dc2626";
            default: return "#6b7280";
        }
    };

    return (
        <div className="resume-container">

            <h2>AI Resume Intelligence</h2>

            {/* ================= FORM ================= */}
            <div className="card">

                <textarea
                    placeholder="Paste Job Description..."
                    value={jd}
                    onChange={e => setJd(e.target.value)}
                    rows={5}
                />

                <input
                    placeholder="Resume Folder Path"
                    value={path}
                    onChange={e => setPath(e.target.value)}
                />

                {/* 🔥 QUALIFICATION BLOCK */}
                <div style={{ marginTop: 15 }}>
                    <label>
                        <input
                            type="checkbox"
                            checked={considerQualification}
                            onChange={e => setConsiderQualification(e.target.checked)}
                        />
                        &nbsp; Apply Qualification Filter
                    </label>

                    {considerQualification && (
                        <input
                            placeholder="Required Qualification (e.g. B.Tech)"
                            value={requiredQual}
                            onChange={e => setRequiredQual(e.target.value)}
                            style={{ marginTop: 8, display: "block" }}
                        />
                    )}
                </div>

                {/* 🔥 EXPERIENCE BLOCK */}
                <div style={{ marginTop: 15 }}>
                    <label>
                        <input
                            type="checkbox"
                            checked={considerExperience}
                            onChange={e => setConsiderExperience(e.target.checked)}
                        />
                        &nbsp; Apply Experience Filter
                    </label>

                    {considerExperience && (
                        <input
                            type="number"
                            placeholder="Required Experience (years)"
                            value={requiredExp}
                            onChange={e => setRequiredExp(e.target.value)}
                            style={{ marginTop: 8, display: "block" }}
                        />
                    )}
                </div>

                <div style={{ marginTop: 15 }}>
                    <input
                        type="number"
                        placeholder="Minimum Score Filter"
                        value={minScore}
                        onChange={e => setMinScore(e.target.value)}
                    />
                </div>

                <button onClick={analyze} disabled={loading} style={{ marginTop: 15 }}>
                    {loading ? "Analyzing..." : "Analyze"}
                </button>

                {error && <p style={{ color: "red" }}>{error}</p>}
            </div>

            {/* ================= GRAPH ================= */}
            {filtered.length > 0 && (
                <ResponsiveContainer width="100%" height={250}>
                    <BarChart data={filtered}>
                        <XAxis dataKey="name" />
                        <YAxis />
                        <Tooltip />
                        <Bar dataKey="final_score" fill="#4f46e5" />
                    </BarChart>
                </ResponsiveContainer>
            )}

            {/* ================= TABLE ================= */}
            {filtered.length > 0 && (
                <div style={{ marginTop: 20 }}>
                    <table className="grid-table">
                        <thead>
                            <tr>
                                <th>Candidate</th>
                                <th>Score</th>
                                <th>Matched Skills</th>
                                <th>Missing Skills</th>
                                <th>Recommendation</th>
                                <th>AI Summary</th>
                                <th>PDF</th>
                            </tr>
                        </thead>

                        <tbody>
                            {filtered.map((r, index) => (
                                <tr key={index}>
                                    <td><strong>{r.name}</strong></td>
                                    <td>{r.final_score}%</td>
                                    <td>{(r.matched || []).join(", ")}</td>
                                    <td>{(r.missing || []).join(", ")}</td>

                                    <td>
                                        <span style={{
                                            padding: "4px 10px",
                                            borderRadius: 20,
                                            color: "white",
                                            background: verdictColor(r.recommendation),
                                            fontSize: 12
                                        }}>
                                            {r.recommendation}
                                        </span>
                                    </td>

                                    <td style={{ maxWidth: 350 }}>
                                        <details>
                                            <summary style={{ cursor: "pointer", color: "#4f46e5" }}>
                                                View
                                            </summary>
                                            <div style={{
                                                whiteSpace: "pre-wrap",
                                                fontSize: 12,
                                                marginTop: 5
                                            }}>
                                                {r.explanation}
                                            </div>
                                        </details>
                                    </td>

                                    <td>
                                        <button
                                            onClick={async () => {
                                                const f = new FormData();
                                                f.append("name", r.name);
                                                f.append("jd", jd);
                                                f.append("folder_path", path);
                                                f.append("required_qualification", requiredQual || "");
                                                f.append("required_experience", requiredExp || 0);
                                                f.append("consider_qualification", considerQualification);
                                                f.append("consider_experience", considerExperience);

                                                const res = await axios.post(
                                                    `${API}/export-candidate-pdf`,
                                                    f
                                                );

                                                window.open(
                                                    `http://127.0.0.1:8000/${res.data.pdf_path}`,
                                                    "_blank"
                                                );
                                            }}
                                        >
                                            Download
                                        </button>
                                    </td>

                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            )}

        </div>
    );
}
