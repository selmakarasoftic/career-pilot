import { useEffect } from "react";
import { getHealth } from "./services/api.js";
import { useHealthStore } from "./store/useHealthStore.js";

function App() {
  const { status, error, setStatus, setError } = useHealthStore();

  useEffect(() => {
    let active = true;

    getHealth()
      .then((health) => {
        if (active) setStatus(health.status);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      });

    return () => {
      active = false;
    };
  }, [setStatus, setError]);

  return (
    <main>
      <h1>CareerPilot</h1>
      {status === "loading" && <p>Checking API status...</p>}
      {status === "ok" && <p role="status">API status: ok</p>}
      {error && <p role="alert">API status check failed: {error}</p>}
    </main>
  );
}

export default App;
