import React from "react";

function ActionCenter({ actions }) {
    return (
        <div className="card">
            <h3>Action Center</h3>

            {actions.length === 0 && <p>No actions created.</p>}

            {actions.map(a => (
                <div key={a.id} style={{ marginBottom: 10 }}>
                    <b>{a.name}</b> → {a.issue}
                    <span style={{ marginLeft: 10 }}>
                        Status: <b>{a.status}</b>
                    </span>
                </div>
            ))}
        </div>
    );
}

export default ActionCenter;
