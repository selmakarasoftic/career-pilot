import { useEffect, useState } from "react";
import {
  askRag,
  createApplication,
  createCompany,
  createSkill,
  deleteApplication,
  deleteCompany,
  deleteSkill,
  getApplication,
  getHealth,
  getMe,
  listApplications,
  listCompanies,
  listDeadlines,
  listInterviews,
  listSkills,
  listStatuses,
  login,
  logout,
  register,
  updateApplication,
  updateCompany,
  updateSkill,
} from "./services/api.js";
import ApplicationRelatedResources from "./ApplicationRelatedResources.jsx";
import { useAuthStore } from "./store/useAuthStore.js";
import { useHealthStore } from "./store/useHealthStore.js";
import { useResourceStore } from "./store/useResourceStore.js";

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
  const applications = useResourceStore((state) => state.applications);
  const statuses = useResourceStore((state) => state.statuses);
  const interviews = useResourceStore((state) => state.interviews);
  const deadlines = useResourceStore((state) => state.deadlines);
  const setApplications = useResourceStore((state) => state.setApplications);
  const setCompanies = useResourceStore((state) => state.setCompanies);
  const setStatuses = useResourceStore((state) => state.setStatuses);
  const setInterviews = useResourceStore((state) => state.setInterviews);
  const setDeadlines = useResourceStore((state) => state.setDeadlines);
  const setResourceLoading = useResourceStore((state) => state.setLoading);
  const setResourceError = useResourceStore((state) => state.setError);
  const clearResources = useResourceStore((state) => state.clearResources);
  const resourceLoading = useResourceStore((state) => state.loading);
  const resourceError = useResourceStore((state) => state.error);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [authenticatedUser, setAuthenticatedUser] = useState(user);

  useEffect(() => {
    let active = true;
    if (!accessToken) {
      navigate("/login");
      return;
    }
    setLoading(true);
    setResourceLoading(true);
    setError("");
    setResourceError(null);
    clearResources();
    Promise.all([
      getMe(accessToken),
      listApplications(accessToken),
      listCompanies(accessToken),
      listStatuses(accessToken),
      listInterviews(accessToken),
      listDeadlines(accessToken),
    ])
      .then(([identity, applicationRows, companyRows, statusRows, interviewRows, deadlineRows]) => {
        if (!active) return;
        setAuthenticatedUser(identity);
        setApplications(applicationRows);
        setCompanies(companyRows);
        setStatuses(statusRows);
        setInterviews(interviewRows);
        setDeadlines(deadlineRows);
      })
      .catch((requestError) => {
        if (active && requestError.status === 401) {
          clearAuthenticated();
          navigate("/login");
        } else if (active) {
          setError(requestError.message);
          setResourceError(requestError.message);
        }
      })
      .finally(() => {
        if (active) {
          setLoading(false);
          setResourceLoading(false);
        }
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
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
        return;
      }
      setError(requestError.message);
    }
    clearAuthenticated();
    navigate("/login");
  }

  const now = new Date();
  const upcomingInterviews = interviews
    .filter((item) => item.status === "scheduled" && new Date(item.scheduled_at) >= now)
    .sort((a, b) => new Date(a.scheduled_at) - new Date(b.scheduled_at))
    .slice(0, 5);
  const upcomingDeadlines = deadlines
    .filter((item) => new Date(item.due_at) >= now)
    .sort((a, b) => new Date(a.due_at) - new Date(b.due_at))
    .slice(0, 5);
  const currentUser = authenticatedUser?.id === user?.id ? authenticatedUser : null;

  return (
    <div className="app-shell">
      <header className="topbar">
        <button className="brand" type="button" onClick={() => navigate("/dashboard")}>
          CareerPilot
        </button>
        <nav aria-label="Primary navigation">
          <button type="button" onClick={() => navigate("/dashboard")}>Dashboard</button>
          <button type="button" onClick={() => navigate("/applications")}>Applications</button>
          <button type="button" onClick={() => navigate("/ask")}>Ask</button>
          <button type="button" onClick={() => navigate("/companies")}>Companies</button>
          <button type="button" onClick={() => navigate("/skills")}>Skills</button>
        </nav>
        <div className="account">
          {currentUser && <span>{currentUser.email}</span>}
          <button type="button" onClick={handleLogout} disabled={loading}>
            Logout
          </button>
        </div>
      </header>
      <main>
        <div className="page-heading">
          <div>
            <p className="eyebrow">Overview</p>
            <h1>Dashboard</h1>
          </div>
          <button type="button" onClick={() => navigate("/applications")}>Manage applications</button>
        </div>
        {(loading || resourceLoading) && <p role="status">Loading dashboard...</p>}
        {(error || resourceError) && <p className="error" role="alert">{error || resourceError}</p>}
        <section className="status-grid" aria-label="Application status counts">
          {statuses.map((status) => (
            <article className="stat-card" key={status.code}>
              <strong>{applications.filter((item) => item.status_code === status.code).length}</strong>
              <span>{status.label}</span>
            </article>
          ))}
        </section>
        <div className="dashboard-columns">
          <section className="panel">
            <h2>Upcoming interviews</h2>
            {upcomingInterviews.length === 0 ? (
              <p className="empty">No upcoming interviews.</p>
            ) : (
              <ul className="summary-list">
                {upcomingInterviews.map((item) => (
                  <li key={item.id}>
                    <span>{new Date(item.scheduled_at).toLocaleString()}</span>
                    <button type="button" onClick={() => navigate(`/applications/${item.application_id}`)}>View</button>
                  </li>
                ))}
              </ul>
            )}
          </section>
          <section className="panel">
            <h2>Upcoming deadlines</h2>
            {upcomingDeadlines.length === 0 ? (
              <p className="empty">No upcoming deadlines.</p>
            ) : (
              <ul className="summary-list">
                {upcomingDeadlines.map((item) => (
                  <li key={item.id}>
                    <span><strong>{item.title}</strong><small>{new Date(item.due_at).toLocaleString()}</small></span>
                    <button type="button" onClick={() => navigate(`/applications/${item.application_id}`)}>View</button>
                  </li>
                ))}
              </ul>
            )}
          </section>
        </div>
      </main>
    </div>
  );
}

function ApplicationNavigation({ authenticatedUser, onLogout }) {
  return (
    <header className="topbar">
      <button className="brand" type="button" onClick={() => navigate("/dashboard")}>
        CareerPilot
      </button>
      <nav aria-label="Primary navigation">
        <button type="button" onClick={() => navigate("/dashboard")}>Dashboard</button>
        <button type="button" onClick={() => navigate("/applications")}>Applications</button>
        <button type="button" onClick={() => navigate("/ask")}>Ask</button>
        <button type="button" onClick={() => navigate("/companies")}>Companies</button>
        <button type="button" onClick={() => navigate("/skills")}>Skills</button>
      </nav>
      <div className="account">
        {authenticatedUser && <span>{authenticatedUser.email}</span>}
        <button type="button" onClick={onLogout}>Logout</button>
      </div>
    </header>
  );
}

function RagAskPage() {
  const accessToken = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const clearAuthenticated = useAuthStore((state) => state.clearAuthenticated);
  const [question, setQuestion] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleLogout() {
    try {
      await logout(accessToken);
    } catch (requestError) {
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
        return;
      }
      setError(requestError.message);
    }
    clearAuthenticated();
    navigate("/login");
  }

  async function handleAsk(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      const response = await askRag(accessToken, question);
      if (useAuthStore.getState().accessToken !== accessToken) return;
      setResult(response);
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    } finally {
      if (useAuthStore.getState().accessToken === accessToken) {
        setLoading(false);
      }
    }
  }

  return (
    <div className="app-shell">
      <ApplicationNavigation authenticatedUser={user} onLogout={handleLogout} />
      <main>
        <div className="page-heading">
          <div>
            <p className="eyebrow">Career knowledge</p>
            <h1>Ask CareerPilot</h1>
            <p className="rag-guidance">
              Job descriptions show employer requirements; personal notes are not
              independently verified.
            </p>
          </div>
        </div>
        <section className="panel" aria-labelledby="rag-question-heading">
          <h2 id="rag-question-heading">Ask a question</h2>
          <p>Answers use your job descriptions and personal notes.</p>
          <form className="rag-question-form" onSubmit={handleAsk}>
            <label htmlFor="rag-question">Question</label>
            <textarea
              id="rag-question"
              value={question}
              onChange={(event) => setQuestion(event.target.value)}
              maxLength={2000}
              placeholder="What experience is relevant to my saved roles?"
              rows={4}
              required
            />
            <button type="submit" disabled={loading || !question.trim()}>
              {loading ? "Asking..." : "Ask"}
            </button>
          </form>
          {loading && <p role="status">Searching your job descriptions and notes...</p>}
          {error && <p className="error" role="alert">{error}</p>}
          {result && (
            <section className="rag-result" aria-live="polite">
              <h2>Answer</h2>
              <p className="rag-answer">{result.answer}</p>
              {result.sources.length === 0 ? (
                <p className="empty" role="status">
                  No matching sources were found in your job descriptions or notes.
                </p>
              ) : (
                <section aria-labelledby="rag-sources-heading">
                  <h3 id="rag-sources-heading">Sources</h3>
                  <ul className="rag-source-list">
                    {result.sources.map((source) => (
                      <li key={`${source.source_type}-${source.source_id}`}>
                        <article className="rag-source-card">
                          <p className="eyebrow">
                            {source.source_type === "job_description"
                              ? "Job description"
                              : "Personal note"}
                          </p>
                          <h4>{source.job_title}</h4>
                          <p>{source.excerpt}</p>
                        </article>
                      </li>
                    ))}
                  </ul>
                </section>
              )}
            </section>
          )}
        </section>
      </main>
    </div>
  );
}

const managementResources = {
  companies: {
    label: "Companies",
    singular: "Company",
    list: listCompanies,
    create: createCompany,
    update: updateCompany,
    remove: deleteCompany,
    website: true,
  },
  skills: {
    label: "Skills",
    singular: "Skill",
    list: listSkills,
    create: createSkill,
    update: updateSkill,
    remove: deleteSkill,
    website: false,
  },
};

function ResourceManagementPage({ resourceType }) {
  const accessToken = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const clearAuthenticated = useAuthStore((state) => state.clearAuthenticated);
  const resource = managementResources[resourceType];
  const [rows, setRows] = useState([]);
  const [editing, setEditing] = useState(null);
  const [name, setName] = useState("");
  const [website, setWebsite] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function reloadRows() {
    const items = await resource.list(accessToken);
    if (useAuthStore.getState().accessToken !== accessToken) return false;
    setRows(items);
    return true;
  }

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    resource.list(accessToken)
      .then((items) => {
        if (active && useAuthStore.getState().accessToken === accessToken) {
          setRows(items);
        }
      })
      .catch((requestError) => {
        if (!active || useAuthStore.getState().accessToken !== accessToken) return;
        if (requestError.status === 401) {
          clearAuthenticated();
          navigate("/login");
        } else {
          setError(requestError.message);
        }
      })
      .finally(() => {
        if (active && useAuthStore.getState().accessToken === accessToken) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [accessToken, resourceType]);

  function startEditing(row) {
    setEditing(row);
    setName(row.name);
    setWebsite(row.website ?? "");
    setError("");
    setSuccess("");
  }

  function cancelEditing() {
    setEditing(null);
    setName("");
    setWebsite("");
  }

  async function saveResource(event) {
    event.preventDefault();
    setSaving(true);
    setError("");
    setSuccess("");
    const payload = {
      name,
      ...(resource.website ? { website: website || null } : {}),
    };
    try {
      if (editing) {
        await resource.update(accessToken, editing.id, payload);
      } else {
        await resource.create(accessToken, payload);
      }
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (!(await reloadRows())) return;
      setSuccess(`${resource.singular} ${editing ? "updated" : "created"}.`);
      cancelEditing();
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    } finally {
      if (useAuthStore.getState().accessToken === accessToken) {
        setSaving(false);
      }
    }
  }

  async function removeResource(row) {
    if (!window.confirm(`Delete ${row.name}?`)) return;
    setError("");
    setSuccess("");
    try {
      await resource.remove(accessToken, row.id);
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (!(await reloadRows())) return;
      setSuccess(`${resource.singular} deleted.`);
      if (editing?.id === row.id) cancelEditing();
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    }
  }

  async function handleLogout() {
    try {
      await logout(accessToken);
    } catch (requestError) {
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
        return;
      }
      setError(requestError.message);
    }
    clearAuthenticated();
    navigate("/login");
  }

  return (
    <div className="app-shell">
      <ApplicationNavigation authenticatedUser={user} onLogout={handleLogout} />
      <main>
        <div className="page-heading">
          <div>
            <p className="eyebrow">Manage resources</p>
            <h1>{resource.label}</h1>
          </div>
          <button type="button" onClick={cancelEditing}>
            Add {resource.singular.toLowerCase()}
          </button>
        </div>
        {loading && <p role="status">Loading {resource.label.toLowerCase()}...</p>}
        {error && <p className="error" role="alert">{error}</p>}
        {success && <p className="success" role="status">{success}</p>}
        {(!loading || rows.length > 0) && (
          <section className="panel">
            <h2>{editing ? `Edit ${resource.singular.toLowerCase()}` : `Add ${resource.singular.toLowerCase()}`}</h2>
            <form className="resource-form" onSubmit={saveResource}>
              <label>
                Name
                <input value={name} onChange={(event) => setName(event.target.value)} required />
              </label>
              {resource.website && (
                <label>
                  Website
                  <input
                    type="url"
                    value={website}
                    onChange={(event) => setWebsite(event.target.value)}
                  />
                </label>
              )}
              <div className="form-actions wide-field">
                <button type="submit" disabled={saving}>
                  {saving ? "Saving..." : editing ? "Save changes" : `Add ${resource.singular.toLowerCase()}`}
                </button>
                {editing && (
                  <button className="secondary" type="button" onClick={cancelEditing}>
                    Cancel
                  </button>
                )}
              </div>
            </form>
          </section>
        )}
        {!loading && !error && rows.length === 0 ? (
          <p className="empty panel">No {resource.label.toLowerCase()} yet.</p>
        ) : (
          <div className="application-list">
            {rows.map((row) => (
              <article className="application-card" key={row.id}>
                <div>
                  <h2>{row.name}</h2>
                  {resource.website && row.website && (
                    <p><a href={row.website} target="_blank" rel="noreferrer">{row.website}</a></p>
                  )}
                </div>
                <div className="card-actions">
                  <button type="button" onClick={() => startEditing(row)}>Edit</button>
                  <button className="danger" type="button" onClick={() => removeResource(row)}>Delete</button>
                </div>
              </article>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

function ApplicationForm({ application, companies, statuses, onSave, onCancel, saving }) {
  const [form, setForm] = useState({
    company_id: application?.company_id ?? "",
    status_code: application?.status_code ?? "saved",
    job_title: application?.job_title ?? "",
    job_url: application?.job_url ?? "",
    description: application?.description ?? "",
    applied_at: application?.applied_at ?? "",
  });

  function updateField(event) {
    setForm((current) => ({ ...current, [event.target.name]: event.target.value }));
  }

  return (
    <form
      className="resource-form"
      onSubmit={(event) => {
        event.preventDefault();
        onSave({
          company_id: Number(form.company_id),
          status_code: form.status_code,
          job_title: form.job_title,
          job_url: form.job_url || null,
          description: form.description || null,
          applied_at: form.applied_at || null,
        });
      }}
    >
      <label>
        Company
        <select name="company_id" value={form.company_id} onChange={updateField} required>
          <option value="">Select a company</option>
          {companies.map((company) => (
            <option key={company.id} value={company.id}>{company.name}</option>
          ))}
        </select>
      </label>
      <label>
        Status
        <select name="status_code" value={form.status_code} onChange={updateField}>
          {statuses.map((status) => (
            <option key={status.code} value={status.code}>{status.label}</option>
          ))}
        </select>
      </label>
      <label>
        Job title
        <input name="job_title" value={form.job_title} onChange={updateField} required />
      </label>
      <label>
        Job URL
        <input name="job_url" type="url" value={form.job_url} onChange={updateField} />
      </label>
      <label>
        Applied at
        <input name="applied_at" type="date" value={form.applied_at} onChange={updateField} />
      </label>
      <label className="wide-field">
        Description
        <textarea name="description" value={form.description} onChange={updateField} rows="4" />
      </label>
      <div className="form-actions wide-field">
        <button type="submit" disabled={saving}>{saving ? "Saving..." : "Save"}</button>
        {onCancel && <button className="secondary" type="button" onClick={onCancel}>Cancel</button>}
      </div>
    </form>
  );
}

function ApplicationsPage({ applicationId }) {
  const accessToken = useAuthStore((state) => state.accessToken);
  const user = useAuthStore((state) => state.user);
  const clearAuthenticated = useAuthStore((state) => state.clearAuthenticated);
  const applications = useResourceStore((state) => state.applications);
  const companies = useResourceStore((state) => state.companies);
  const statuses = useResourceStore((state) => state.statuses);
  const setApplications = useResourceStore((state) => state.setApplications);
  const setCompanies = useResourceStore((state) => state.setCompanies);
  const setStatuses = useResourceStore((state) => state.setStatuses);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [keyword, setKeyword] = useState("");
  const [companyFilter, setCompanyFilter] = useState("");
  const [statusFilter, setStatusFilter] = useState("");
  const [showCreate, setShowCreate] = useState(false);
  const [editing, setEditing] = useState(null);
  const [detail, setDetail] = useState(null);
  const [detailAccessToken, setDetailAccessToken] = useState(null);

  async function loadRows(filters = {}) {
    setLoading(true);
    setError("");
    try {
      const [applicationRows, companyRows, statusRows] = await Promise.all([
        listApplications(accessToken, filters),
        listCompanies(accessToken),
        listStatuses(accessToken),
      ]);
      if (useAuthStore.getState().accessToken !== accessToken) return;
      setApplications(applicationRows);
      setCompanies(companyRows);
      setStatuses(statusRows);
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    } finally {
        if (useAuthStore.getState().accessToken === accessToken) {
          setLoading(false);
        }
    }
  }

  useEffect(() => {
    loadRows({
      companyId: companyFilter || undefined,
      statusCode: statusFilter || undefined,
    });
  }, [accessToken, companyFilter, statusFilter]);

  useEffect(() => {
    if (!applicationId) {
      setDetail(null);
      return;
    }
    setLoading(true);
    setError("");
    let active = true;
    getApplication(accessToken, applicationId)
      .then((row) => {
        if (!active || useAuthStore.getState().accessToken !== accessToken) return;
        setDetail(row);
        setDetailAccessToken(accessToken);
      })
      .catch((requestError) => {
        if (!active || useAuthStore.getState().accessToken !== accessToken) return;
        if (requestError.status === 401) {
          clearAuthenticated();
          navigate("/login");
        } else {
          setError(requestError.message);
        }
      })
      .finally(() => {
        if (active && useAuthStore.getState().accessToken === accessToken) {
          setLoading(false);
        }
      });
    return () => {
      active = false;
    };
  }, [accessToken, applicationId]);

  async function handleLogout() {
    try {
      await logout(accessToken);
    } catch (requestError) {
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
        return;
      }
      setError(requestError.message);
    }
    clearAuthenticated();
    navigate("/login");
  }

  async function saveApplication(payload) {
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      if (editing) {
        const updatedApplication = await updateApplication(accessToken, editing.id, payload);
        if (useAuthStore.getState().accessToken !== accessToken) return;
        setDetail(updatedApplication);
        setDetailAccessToken(accessToken);
        setSuccess("Application updated.");
        setEditing(null);
      } else {
        await createApplication(accessToken, payload);
        if (useAuthStore.getState().accessToken !== accessToken) return;
        setSuccess("Application created.");
        setShowCreate(false);
      }
      await loadRows({
        companyId: companyFilter || undefined,
        statusCode: statusFilter || undefined,
      });
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    } finally {
      if (useAuthStore.getState().accessToken === accessToken) {
        setSaving(false);
      }
    }
  }

  async function removeApplication(application) {
    if (!window.confirm(`Delete ${application.job_title}?`)) return;
    setError("");
    setSuccess("");
    try {
      await deleteApplication(accessToken, application.id);
      if (useAuthStore.getState().accessToken !== accessToken) return;
      setSuccess("Application deleted.");
      if (applicationId) navigate("/applications");
      await loadRows({
        companyId: companyFilter || undefined,
        statusCode: statusFilter || undefined,
      });
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return;
      if (requestError.status === 401) {
        clearAuthenticated();
        navigate("/login");
      } else {
        setError(requestError.message);
      }
    }
  }

  const companyName = (companyId) =>
    companies.find((company) => company.id === companyId)?.name ?? "Unknown company";
  const statusLabel = (statusCode) =>
    statuses.find((status) => status.code === statusCode)?.label ?? statusCode;
  const currentDetail =
    detailAccessToken === accessToken && String(detail?.id) === applicationId
      ? detail
      : null;
  const visibleApplications = applications.filter((application) => {
    const query = keyword.trim().toLowerCase();
    if (!query) return true;
    return (
      application.job_title.toLowerCase().includes(query) ||
      companyName(application.company_id).toLowerCase().includes(query)
    );
  });

  return (
    <div className="app-shell">
      <ApplicationNavigation authenticatedUser={user} onLogout={handleLogout} />
      <main>
        <div className="page-heading">
          <div>
            <p className="eyebrow">Job search</p>
            <h1>{applicationId ? "Application details" : "Applications"}</h1>
          </div>
          {!applicationId && (
            <button type="button" onClick={() => { setShowCreate(true); setEditing(null); }}>
              Add application
            </button>
          )}
        </div>
        {loading && <p role="status">Loading applications...</p>}
        {error && <p className="error" role="alert">{error}</p>}
        {success && <p className="success" role="status">{success}</p>}

        {applicationId ? (
          currentDetail ? (
            <>
              <section className="panel detail-panel">
                <button className="link-button" type="button" onClick={() => navigate("/applications")}>
                  Back to applications
                </button>
                <h2>{currentDetail.job_title}</h2>
                <dl>
                  <div><dt>Company</dt><dd>{companyName(currentDetail.company_id)}</dd></div>
                  <div><dt>Status</dt><dd>{statusLabel(currentDetail.status_code)}</dd></div>
                  <div><dt>Applied</dt><dd>{currentDetail.applied_at || "Not recorded"}</dd></div>
                  <div><dt>Job URL</dt><dd>{currentDetail.job_url ? <a href={currentDetail.job_url} target="_blank" rel="noreferrer">Open job</a> : "None"}</dd></div>
                </dl>
                {currentDetail.description && <p>{currentDetail.description}</p>}
                {editing?.id === currentDetail.id ? (
                  <ApplicationForm
                    application={currentDetail}
                    companies={companies}
                    statuses={statuses}
                    onSave={(payload) => saveApplication(payload)}
                    onCancel={() => setEditing(null)}
                    saving={saving}
                  />
                ) : (
                  <div className="form-actions">
                    <button type="button" onClick={() => setEditing(currentDetail)}>Edit</button>
                    <button className="danger" type="button" onClick={() => removeApplication(currentDetail)}>Delete</button>
                  </div>
                )}
              </section>
              <ApplicationRelatedResources
                applicationId={applicationId}
                accessToken={accessToken}
              />
            </>
          ) : null
        ) : (
          <>
            {showCreate && (
              <section className="panel">
                <h2>Add application</h2>
                <ApplicationForm
                  companies={companies}
                  statuses={statuses}
                  onSave={saveApplication}
                  onCancel={() => setShowCreate(false)}
                  saving={saving}
                />
              </section>
            )}
            <section className="filters" aria-label="Application filters">
              <label>
                Search
                <input
                  type="search"
                  value={keyword}
                  onChange={(event) => setKeyword(event.target.value)}
                  placeholder="Job title or company"
                />
              </label>
              <label>
                Company
                <select value={companyFilter} onChange={(event) => setCompanyFilter(event.target.value)}>
                  <option value="">All companies</option>
                  {companies.map((company) => (
                    <option key={company.id} value={company.id}>{company.name}</option>
                  ))}
                </select>
              </label>
              <label>
                Status
                <select value={statusFilter} onChange={(event) => setStatusFilter(event.target.value)}>
                  <option value="">All statuses</option>
                  {statuses.map((status) => (
                    <option key={status.code} value={status.code}>{status.label}</option>
                  ))}
                </select>
              </label>
            </section>
            {visibleApplications.length === 0 ? (
              <p className="empty panel">No applications match these filters.</p>
            ) : (
              <div className="application-list">
                {visibleApplications.map((application) => (
                  <article className="application-card" key={application.id}>
                    {editing?.id === application.id ? (
                      <ApplicationForm
                        application={application}
                        companies={companies}
                        statuses={statuses}
                        onSave={saveApplication}
                        onCancel={() => setEditing(null)}
                        saving={saving}
                      />
                    ) : (
                      <>
                        <div>
                          <p className="eyebrow">{companyName(application.company_id)}</p>
                          <h2>{application.job_title}</h2>
                          <p>{statusLabel(application.status_code)}</p>
                        </div>
                        <div className="card-actions">
                          <button type="button" onClick={() => navigate(`/applications/${application.id}`)}>View</button>
                          <button type="button" onClick={() => setEditing(application)}>Edit</button>
                          <button className="danger" type="button" onClick={() => removeApplication(application)}>Delete</button>
                        </div>
                      </>
                    )}
                  </article>
                ))}
              </div>
            )}
          </>
        )}
      </main>
    </div>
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
    if (
      (route === "/dashboard" ||
        route === "/applications" ||
        route.startsWith("/applications/") ||
        route === "/ask" ||
        route === "/companies" ||
        route === "/skills") &&
      !accessToken
    ) {
      navigate("/login");
    }
  }, [route, accessToken]);

  if (route === "/dashboard") {
    return accessToken ? <Dashboard /> : <AuthForm mode="login" />;
  }
  if (route === "/applications" || route.startsWith("/applications/")) {
    if (!accessToken) return <AuthForm mode="login" />;
    const applicationId = route.match(/^\/applications\/([^/]+)$/)?.[1];
    return <ApplicationsPage applicationId={applicationId} />;
  }
  if (route === "/companies" || route === "/skills") {
    if (!accessToken) return <AuthForm mode="login" />;
    return <ResourceManagementPage key={route} resourceType={route.slice(1)} />;
  }
  if (route === "/ask") {
    if (!accessToken) return <AuthForm mode="login" />;
    return <RagAskPage />;
  }
  if (route === "/register") return <AuthForm mode="register" />;
  return <AuthForm mode="login" />;
}

export default App;
