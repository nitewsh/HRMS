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

    const [considerQualification, setConsiderQualification] = useState(false);
    const [considerExperience, setConsiderExperience] = useState(false);

    /* ================= ANALYZE ================= */

    const analyze = async () => {
        try {
            setLoading(true);
            setError("");

            const f = new FormData();
            f.append("jd", jd);
            f.append("folder_path", path);
            f.append("required_qualification", requiredQual || "");
            f.append("required_experience", requiredExp || 0);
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

    /* ================= DOWNLOAD HELPER ================= */

    const downloadBlob = (data, filename) => {
        const blob = new Blob([data], { type: "application/pdf" });
        const url = window.URL.createObjectURL(blob);

        const link = document.createElement("a");
        link.href = url;
        link.setAttribute("download", filename);

        document.body.appendChild(link);
        link.click();
        link.remove();
    };

    /* ================= FULL REPORT DOWNLOAD ================= */

    const downloadFullReport = async () => {
        try {
            const f = new FormData();
            f.append("jd", jd);
            f.append("folder_path", path);
            f.append("required_qualification", requiredQual || "");
            f.append("required_experience", requiredExp || 0);
            f.append("consider_qualification", considerQualification);
            f.append("consider_experience", considerExperience);

            const response = await axios.post(
                `${API}/export-full-report`,
                f,
                { responseType: "blob" }   // 🔥 IMPORTANT
            );

            downloadBlob(response.data, "Enterprise_Resume_Report.pdf");

        } catch (err) {
            console.error(err);
            alert("Full report download failed");
        }
    };

    /* ================= CANDIDATE DOWNLOAD ================= */

    const downloadCandidate = async (candidateName) => {
        try {
            const f = new FormData();
            f.append("name", candidateName);
            f.append("jd", jd);
            f.append("folder_path", path);
            f.append("required_qualification", requiredQual || "");
            f.append("required_experience", requiredExp || 0);
            f.append("consider_qualification", considerQualification);
            f.append("consider_experience", considerExperience);

            const response = await axios.post(
                `${API}/export-candidate-pdf`,
                f,
                { responseType: "blob" }   // 🔥 IMPORTANT
            );

            downloadBlob(
                response.data,
                candidateName.replace(".pdf", "") + "_Report.pdf"
            );

        } catch (err) {
            console.error(err);
            alert("Candidate download failed");
        }
    };

    /* ================= VERDICT COLOR ================= */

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

            {/* ✅ SINGLE TITLE */}
            <h2 style={{ marginBottom: 20 }}>AI Resume Intelligence</h2>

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
                    style={{ marginTop: 10 }}
                />

                {/* ✅ FILTERS SIDE BY SIDE */}
                <div
                    style={{
                        display: "flex",
                        gap: 30,
                        marginTop: 20,
                        alignItems: "center",
                        flexWrap: "wrap"
                    }}
                >

                    {/* Qualification */}
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                        <input
                            type="checkbox"
                            checked={considerQualification}
                            onChange={e => setConsiderQualification(e.target.checked)}
                        />
                        <span>Qualification</span>

                        {considerQualification && (
                            <input
                                placeholder="e.g. B.Tech"
                                value={requiredQual}
                                onChange={e => setRequiredQual(e.target.value)}
                                style={{ width: 150 }}
                            />
                        )}
                    </div>

                    {/* Experience */}
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                        <input
                            type="checkbox"
                            checked={considerExperience}
                            onChange={e => setConsiderExperience(e.target.checked)}
                        />
                        <span>Experience</span>

                        {considerExperience && (
                            <input
                                type="number"
                                placeholder="Years"
                                value={requiredExp}
                                onChange={e => setRequiredExp(e.target.value)}
                                style={{ width: 100 }}
                            />
                        )}
                    </div>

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

            {/* ================= FULL REPORT BUTTON ================= */}

            {filtered.length > 0 && (
                <div style={{ marginTop: 20 }}>
                    <button onClick={downloadFullReport}>
                        Download Full Report
                    </button>
                </div>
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
                                <th>Download</th>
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
                                            onClick={() => downloadCandidate(r.name)}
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
