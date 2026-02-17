import React from "react";

export default function ActionDialog({ open, onClose, onSubmit, title }) {
    if (!open) return null;

    return (
        <div className="dialog-overlay">
            <div className="dialog">
                <h3>{title}</h3>

                <textarea placeholder="Enter details..." />

                <div className="dialog-actions">
                    <button onClick={onSubmit}>Submit</button>
                    <button onClick={onClose}>Cancel</button>
                </div>
            </div>
        </div>
    );
}

export default function ActionDialog({ open, onClose, onSave }) {

    const [text, setText] = useState("");

    if (!open) return null;

    return (
        <div className="modal">
            <div className="card">
                <textarea
                    value={text}
                    onChange={e => setText(e.target.value)}
                />
                <button onClick={() => onSave(text)}>Create</button>
                <button onClick={onClose}>Cancel</button>
            </div>
        </div>
    );
}