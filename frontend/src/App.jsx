import { useEffect, useState } from "react";
import { getHealth, getMe, login, logout, register } from "./services/api.js";
import { useAuthStore } from "./store/useAuthStore.js";
import { useHealthStore } from "./store/useHealthStore.js";

function navigate(path) {
  window.location.hash = path;
}

function AuthForm({ mode }) {
  const setAuthenticated = useAuthStore((state) => state.setAuthenticated);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const isRegister = mode === "register";

  return (
    <main>
      <h1>{isRegister ? "Create account" : "Login"}</h1>
      <form
        onSubmit={async (event) => {
          event.preventDefault();
          setLoading(true);
          setError("");
          try {
            const auth = isRegister
              ? await register(email, password)
              : await login(email, password);
            setAuthenticated(auth);
            navigate("/dashboard");
          } catch (requestError) {
            setError(requestError.message);
          } finally {
            setLoading(false);
          }
        }}
      >
        <label>
          Email
          <input
            type="email"
            value={email}
            onChange={(event) => setEmail(event.target.value)}
            required
          />
        </label>
        <label>
          Password
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            minLength={8}
            required
          />
        </label>
        {error && <p role="alert">{error}</p>}
        <button type="submit" disabled={loading}>
          {loading
            ? isRegister
              ? "Creating..."
              : "Logging in..."
            : isRegister
              ? "Register"
              : "Login"}
        </button>
      </form>
      <button type="button" onClick={() => navigate(isRegister ? "/login" : "/register")}>
        {isRegister ? "Already have an account? Login" : "Need an account? Register"}
      </button>
    </main>
  );
}

function Dashboard() {
  const accessToken = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const clearAuthenticated = useAuthStore((state) => state.clearAuthenticated);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [authenticatedUser, setAuthenticatedUser] = useState(user);
  const [validated, setValidated] = useState(false);

  useEffect(() => {
    let active = true;
    if (!accessToken) {
      navigate("/login");
      return;
    }
    getMe(accessToken)
      .then((identity) => {
        if (active) {
          setAuthenticatedUser(identity);
          setValidated(true);
        }
      })
      .catch((requestError) => {
        if (active && requestError.status === 401) {
          clearAuthenticated();
          navigate("/login");
        } else if (active) {
          setError(requestError.message);
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [accessToken]);

  async function handleLogout() {
    setError("");
    try {
      await logout(accessToken);
    } catch (requestError) {
      setError(requestError.message);
    }
    clearAuthenticated();
    navigate("/login");
  }

  return (
    <main>
      <h1>CareerPilot Dashboard</h1>
      {loading && <p>Loading account...</p>}
      {error && <p role="alert">{error}</p>}
      {validated && authenticatedUser && (
        <p role="status">Signed in as {authenticatedUser.email}</p>
      )}
      <button type="button" onClick={handleLogout} disabled={loading}>
        Logout
      </button>
    </main>
  );
}

function App() {
  const accessToken = useAuthStore((state) => state.accessToken);
  const [route, setRoute] = useState(window.location.hash.slice(1) || "/login");
  const { status, setStatus, setError } = useHealthStore();

  useEffect(() => {
    const handleHashChange = () => {
      setRoute(window.location.hash.slice(1) || "/login");
    };
    window.addEventListener("hashchange", handleHashChange);
    getHealth()
      .then((health) => setStatus(health.status))
      .catch((requestError) => setError(requestError.message));
    return () => window.removeEventListener("hashchange", handleHashChange);
  }, [setStatus, setError]);

  useEffect(() => {
    if (route === "/dashboard" && !accessToken) {
      navigate("/login");
    }
  }, [route, accessToken]);

  if (route === "/dashboard") {
    return accessToken ? <Dashboard /> : <AuthForm mode="login" />;
  }
  if (route === "/register") return <AuthForm mode="register" />;
  return <AuthForm mode="login" />;
}

export default App;
