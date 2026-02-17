import React, { useEffect, useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8000";

export default function ActionCenter() {

    const [alerts, setAlerts] = useState([]);

    /* ================= LOAD ALERTS ================= */

    const loadAlerts = () => {
        axios.get(`${API}/action-center`)
            .then(res => setAlerts(res.data))
            .catch(err => console.error(err));
    };

    useEffect(() => {
        loadAlerts();
    }, []);

    /* ================= APPROVE ACTION ================= */

    const approveAction = async (id) => {
        try {
            await axios.post(`${API}/action/approve/${id}`);
            loadAlerts(); // reload instead of full page refresh
        } catch (err) {
            console.error(err);
            alert("Error approving action");
        }
    };

    /* ================= EXPORT ================= */

    const exportAlerts = () => {
        window.print();
    };

    return (
        <div>

            <div className="card">
                <h3>Unified Action Center</h3>

                {alerts.length === 0 && <p>No Alerts 🎉</p>}

                {alerts.map((alert, i) => (
                    <div
                        key={i}
                        style={{
                            padding: 10,
                            marginBottom: 12,
                            borderLeft: "5px solid",
                            borderColor:
                                alert.severity === "High" ? "red" :
                                    alert.severity === "Medium" ? "orange" :
                                        "green",
                            background: "#f8fafc",
                            borderRadius: "6px"
                        }}
                    >
                        <strong>{alert.type}</strong> — {alert.employee}
                        <br />
                        <small>Severity: {alert.severity}</small>

                        <div style={{ marginTop: 8 }}>
                            <button
                                onClick={() => approveAction(alert.id)}
                                style={{ marginRight: 10 }}
                            >
                                Approve
                            </button>
                        </div>
                    </div>
                ))}

                {alerts.length > 0 && (
                    <button
                        onClick={exportAlerts}
                        style={{ marginTop: 15 }}
                    >
                        Export Alerts
                    </button>
                )}

            </div>

        </div>
    );
}
