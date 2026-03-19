from flask import Flask, request, redirect, url_for, render_template_string, jsonify
import secrets

app = Flask(__name__)

# Demo users (username: password)
USERS = {
    "admin": "admin",
    "user": "password",
}

# Active tokens → username
TOKENS = {}

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Login</title>
    <style>
        body { font-family: Arial, sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; background: #f0f2f5; }
        .login-box { background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); width: 320px; }
        .login-box h2 { margin-top: 0; text-align: center; }
        .login-box input[type=text], .login-box input[type=password] { width: 100%; padding: 10px; margin: 8px 0; border: 1px solid #ddd; border-radius: 4px; box-sizing: border-box; }
        .login-box button { width: 100%; padding: 10px; background: #0070f3; color: white; border: none; border-radius: 4px; cursor: pointer; font-size: 16px; }
        .login-box button:hover { background: #005bb5; }
        .error { color: red; text-align: center; margin-bottom: 10px; display: none; }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Login</h2>
        <p style="text-align:center;color:#666;margin-top:0;font-size:14px;">Token-Based Authentication</p>
        <div class="error" id="error"></div>
        <form id="loginForm">
            <input type="text" id="username" placeholder="Username" required autofocus>
            <input type="password" id="password" placeholder="Password" required>
            <button type="submit">Sign In</button>
        </form>
    </div>
    <script>
        document.getElementById("loginForm").addEventListener("submit", async (e) => {
            e.preventDefault();
            const resp = await fetch("/login", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({
                    username: document.getElementById("username").value,
                    password: document.getElementById("password").value
                })
            });
            const data = await resp.json();
            if (resp.ok) {
                localStorage.setItem("token", data.token);
                window.location.href = "/";
            } else {
                const err = document.getElementById("error");
                err.textContent = data.error;
                err.style.display = "block";
            }
        });
    </script>
</body>
</html>
"""

HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Home</title>
    <style>
        body { font-family: Arial, sans-serif; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; background: #f0f2f5; }
        .home-box { background: white; padding: 40px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
        .home-box a { display: inline-block; margin-top: 20px; padding: 10px 20px; background: #e00; color: white; text-decoration: none; border-radius: 4px; cursor: pointer; }
        .home-box a:hover { background: #b00; }
        .token-display { margin-top: 15px; padding: 10px; background: #f8f8f8; border: 1px solid #ddd; border-radius: 4px; word-break: break-all; font-family: monospace; font-size: 12px; }
    </style>
</head>
<body>
    <div class="home-box">
        <h2 id="welcome"></h2>
        <p>You are authenticated via HTTP token-based login.</p>
        <div class="token-display" id="tokenDisplay"></div>
        <a id="logoutBtn">Logout</a>
    </div>
    <script>
        const token = localStorage.getItem("token");
        if (!token) { window.location.href = "/login"; }

        fetch("/me", { headers: {"Authorization": "Bearer " + token} })
            .then(r => { if (!r.ok) { localStorage.removeItem("token"); window.location.href = "/login"; } return r.json(); })
            .then(data => {
                document.getElementById("welcome").textContent = "Welcome, " + data.username + "!";
                document.getElementById("tokenDisplay").textContent = "Bearer " + token;
            });

        document.getElementById("logoutBtn").addEventListener("click", async () => {
            await fetch("/logout", { method: "POST", headers: {"Authorization": "Bearer " + token} });
            localStorage.removeItem("token");
            window.location.href = "/login";
        });
    </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HOME_PAGE)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.get_json()
        username = data.get("username", "")
        password = data.get("password", "")
        if USERS.get(username) == password:
            token = secrets.token_hex(32)
            TOKENS[token] = username
            return jsonify({"token": token})
        return jsonify({"error": "Invalid username or password"}), 401
    return render_template_string(LOGIN_PAGE)


@app.route("/me")
def me():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        token = auth[7:]
        username = TOKENS.get(token)
        if username:
            return jsonify({"username": username})
    return jsonify({"error": "Unauthorized"}), 401


@app.route("/logout", methods=["POST"])
def logout():
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        token = auth[7:]
        TOKENS.pop(token, None)
    return jsonify({"message": "Logged out"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
