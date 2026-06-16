import React, { useState } from "react";
import axios from "axios";
import { useNavigate, Link } from "react-router-dom";

const Login = () => {
    const navigate = useNavigate();
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");

    const handleLogin = async (e) => {
        e.preventDefault();

        try {
            await axios.post(
                "http://localhost:8002/auth/login",
                null,
                {
                    params: { email, password },
                    withCredentials: true
                }
            );

            // ✅ Store token (basic simulation)
            const expiryTime = Date.now() + (60 * 60 * 1000); // 1 hour

            localStorage.setItem("token", "authenticated");
            localStorage.setItem("token_expiry", expiryTime);

            alert("Login Successful");

            navigate("/dashboard");

        } catch (error) {
            alert("Invalid Credentials");
        }
    };

    return (
        <div style={{ padding: "50px" }}>
            <h2>Login</h2>

            <form onSubmit={handleLogin}>
                <input
                    type="email"
                    placeholder="Email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    required
                />
                <br /><br />

                <input
                    type="password"
                    placeholder="Password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    required
                />
                <br /><br />

                <button type="submit">Login</button>
            </form>

            <p>
                Don't have an account? <Link to="/signup">Signup</Link>
            </p>
        </div>
    );
};

export default Login;