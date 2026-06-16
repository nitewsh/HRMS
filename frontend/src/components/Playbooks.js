import React, { useEffect, useState } from "react";
import axios from "axios";

const API = "http://127.0.0.1:8002";

export default function Playbooks() {

    const [books, setBooks] = useState([]);

    useEffect(() => {
        axios.get(`${API}/playbooks`)
            .then(res => setBooks(res.data));
    }, []);

    return (
        <div className="card">
            <h3>Playbooks</h3>

            {books.map(b => (
                <div key={b.id}>
                    {b.name}
                    <button>Run</button>
                </div>
            ))}
        </div>
    );
}