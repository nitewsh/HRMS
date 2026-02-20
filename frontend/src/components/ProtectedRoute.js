import React from "react";
import { Navigate } from "react-router-dom";

export default function ProtectedRoute({ children }) {

    const token = localStorage.getItem("token");
    const expiry = localStorage.getItem("token_expiry");

    // ❌ If token or expiry missing → redirect
    if (!token || !expiry) {
        return <Navigate to="/login" />;
    }

    // ❌ If token expired → clear and redirect
    if (Date.now() > Number(expiry)) {
        localStorage.removeItem("token");
        localStorage.removeItem("token_expiry");
        return <Navigate to="/login" />;
    }

    // ✅ Token valid
    return children;
}