const API = {
    baseUrl: "http://127.0.0.1:5000",   // ✅ FIXED

    getToken() {
        return localStorage.getItem("jobpakka_token");
    },

    setToken(token) {
        localStorage.setItem("jobpakka_token", token);
    },

    removeToken() {
        localStorage.removeItem("jobpakka_token");
        localStorage.removeItem("jobpakka_user");
    },

    getUser() {
        const user = localStorage.getItem("jobpakka_user");
        return user ? JSON.parse(user) : null;
    },

    setUser(user) {
        localStorage.setItem("jobpakka_user", JSON.stringify(user));
    },

    async request(endpoint, options = {}) {
        const url = `${this.baseUrl}${endpoint}`;
        const token = this.getToken();

        const headers = {
            "Content-Type": "application/json",
            ...options.headers
        };

        if (token) {
            headers["Authorization"] = `Bearer ${token}`;
        }

        const response = await fetch(url, {
            ...options,
            headers
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Request failed");
        }

        return data;
    },

    auth: {
        async register(email, password, name) {
            const data = await API.request("/auth/register", {
                method: "POST",
                body: JSON.stringify({ email, password, name })
            });

            if (data.access_token) {
                API.setToken(data.access_token);
                API.setUser(data.user);
            }

            return data;
        },

        async login(email, password) {
            const data = await API.request("/auth/login", {
                method: "POST",
                body: JSON.stringify({ email, password })
            });

            if (data.access_token) {
                API.setToken(data.access_token);
                API.setUser(data.user);
            }

            return data;
        }
    }
};