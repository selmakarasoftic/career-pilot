import { useEffect, useState } from "react";
import {
  createApplicationSkill,
  createDeadline,
  createInterview,
  createNote,
  deleteApplicationSkill,
  deleteDeadline,
  deleteInterview,
  deleteNote,
  listApplicationSkills,
  listDeadlines,
  listInterviews,
  listNotes,
  listSkills,
  updateDeadline,
  updateInterview,
  updateNote,
} from "./services/api.js";
import { useAuthStore } from "./store/useAuthStore.js";

const emptyInterview = {
  scheduled_at: "",
  status: "scheduled",
  interview_type: "",
  location: "",
  meeting_url: "",
};

const emptyDeadline = { title: "", due_at: "", description: "" };
const emptyNote = { content: "" };

function toLocalDateTime(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  date.setMinutes(date.getMinutes() - date.getTimezoneOffset());
  return date.toISOString().slice(0, 16);
}

function toIsoDateTime(value) {
  return new Date(value).toISOString();
}

function ApplicationRelatedResources({ applicationId, accessToken }) {
  const clearAuthenticated = useAuthStore((state) => state.clearAuthenticated);
  const [interviews, setInterviews] = useState([]);
  const [deadlines, setDeadlines] = useState([]);
  const [notes, setNotes] = useState([]);
  const [skills, setSkills] = useState([]);
  const [associations, setAssociations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [interviewDraft, setInterviewDraft] = useState(emptyInterview);
  const [deadlineDraft, setDeadlineDraft] = useState(emptyDeadline);
  const [noteDraft, setNoteDraft] = useState(emptyNote);
  const [editingInterview, setEditingInterview] = useState(null);
  const [editingDeadline, setEditingDeadline] = useState(null);
  const [editingNote, setEditingNote] = useState(null);
  const [skillId, setSkillId] = useState("");

  async function fetchResources() {
    const [interviewRows, deadlineRows, noteRows, skillRows, associationRows] =
      await Promise.all([
        listInterviews(accessToken),
        listDeadlines(accessToken),
        listNotes(accessToken),
        listSkills(accessToken),
        listApplicationSkills(accessToken),
      ]);
    if (useAuthStore.getState().accessToken !== accessToken) return null;
    const belongsToApplication = (row) =>
      Number(row.application_id) === Number(applicationId);
    return {
      interviews: interviewRows.filter(belongsToApplication),
      deadlines: deadlineRows.filter(belongsToApplication),
      notes: noteRows.filter(belongsToApplication),
      skills: skillRows,
      associations: associationRows.filter(belongsToApplication),
    };
  }

  function setResources(resources) {
    setInterviews(resources.interviews);
    setDeadlines(resources.deadlines);
    setNotes(resources.notes);
    setSkills(resources.skills);
    setAssociations(resources.associations);
  }

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError("");
    fetchResources()
      .then((resources) => {
        if (active && resources) setResources(resources);
      })
      .catch((requestError) => {
        if (!active || useAuthStore.getState().accessToken !== accessToken) return;
        if (requestError.status === 401) {
          clearAuthenticated();
          window.location.hash = "/login";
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
  }, [applicationId, accessToken]);

  async function reloadResources() {
    const resources = await fetchResources();
    if (!resources) return false;
    setResources(resources);
    return true;
  }

  async function mutate(action, message, afterSuccess) {
    setSaving(true);
    setError("");
    setSuccess("");
    try {
      await action();
      if (useAuthStore.getState().accessToken !== accessToken) return false;
      if (!(await reloadResources())) return false;
      setSuccess(message);
      afterSuccess?.();
      return true;
    } catch (requestError) {
      if (useAuthStore.getState().accessToken !== accessToken) return false;
      if (requestError.status === 401) {
        clearAuthenticated();
        window.location.hash = "/login";
      } else {
        setError(requestError.message);
      }
      return false;
    } finally {
      if (useAuthStore.getState().accessToken === accessToken) {
        setSaving(false);
      }
    }
  }

  async function saveInterview(event) {
    event.preventDefault();
    const payload = {
      application_id: Number(applicationId),
      scheduled_at: toIsoDateTime(interviewDraft.scheduled_at),
      status: interviewDraft.status,
      interview_type: interviewDraft.interview_type || null,
      location: interviewDraft.location || null,
      meeting_url: interviewDraft.meeting_url || null,
    };
    const saved = await mutate(
      () => editingInterview
        ? updateInterview(accessToken, editingInterview, payload)
        : createInterview(accessToken, payload),
      `Interview ${editingInterview ? "updated" : "created"}.`,
      () => {
        setInterviewDraft(emptyInterview);
        setEditingInterview(null);
      },
    );
    return saved;
  }

  async function removeInterview(interview) {
    if (!window.confirm("Delete this interview?")) return;
    await mutate(
      () => deleteInterview(accessToken, interview.id),
      "Interview deleted.",
    );
  }

  async function saveDeadline(event) {
    event.preventDefault();
    const payload = {
      application_id: Number(applicationId),
      title: deadlineDraft.title,
      due_at: toIsoDateTime(deadlineDraft.due_at),
      description: deadlineDraft.description || null,
    };
    await mutate(
      () => editingDeadline
        ? updateDeadline(accessToken, editingDeadline, payload)
        : createDeadline(accessToken, payload),
      `Deadline ${editingDeadline ? "updated" : "created"}.`,
      () => {
        setDeadlineDraft(emptyDeadline);
        setEditingDeadline(null);
      },
    );
  }

  async function removeDeadline(deadline) {
    if (!window.confirm(`Delete ${deadline.title}?`)) return;
    await mutate(
      () => deleteDeadline(accessToken, deadline.id),
      "Deadline deleted.",
    );
  }

  async function saveNote(event) {
    event.preventDefault();
    const payload = {
      application_id: Number(applicationId),
      content: noteDraft.content,
    };
    await mutate(
      () => editingNote
        ? updateNote(accessToken, editingNote, payload)
        : createNote(accessToken, payload),
      `Note ${editingNote ? "updated" : "created"}.`,
      () => {
        setNoteDraft(emptyNote);
        setEditingNote(null);
      },
    );
  }

  async function removeNote(note) {
    if (!window.confirm("Delete this note?")) return;
    await mutate(() => deleteNote(accessToken, note.id), "Note deleted.");
  }

  async function addSkill(event) {
    event.preventDefault();
    if (!skillId) return;
    await mutate(
      () => createApplicationSkill(accessToken, {
        application_id: Number(applicationId),
        skill_id: Number(skillId),
      }),
      "Skill added to application.",
      () => setSkillId(""),
    );
  }

  async function removeSkill(skill) {
    await mutate(
      () => deleteApplicationSkill(accessToken, applicationId, skill.skill_id),
      "Skill removed from application.",
    );
  }

  const availableSkills = skills.filter(
    (skill) => !associations.some((association) => association.skill_id === skill.id),
  );

  return (
    <div className="application-list">
      <h2>Application resources</h2>
      {loading && <p role="status">Loading application resources...</p>}
      {error && <p className="error" role="alert">{error}</p>}
      {success && <p className="success" role="status">{success}</p>}

      <section className="panel">
        <h3>Interviews</h3>
        <form className="resource-form" onSubmit={saveInterview}>
          <label>
            Scheduled at
            <input
              type="datetime-local"
              value={interviewDraft.scheduled_at}
              onChange={(event) => setInterviewDraft({ ...interviewDraft, scheduled_at: event.target.value })}
              required
            />
          </label>
          <label>
            Status
            <select
              value={interviewDraft.status}
              onChange={(event) => setInterviewDraft({ ...interviewDraft, status: event.target.value })}
            >
              <option value="scheduled">Scheduled</option>
              <option value="completed">Completed</option>
              <option value="cancelled">Cancelled</option>
            </select>
          </label>
          <label>
            Type
            <input
              value={interviewDraft.interview_type}
              onChange={(event) => setInterviewDraft({ ...interviewDraft, interview_type: event.target.value })}
            />
          </label>
          <label>
            Location
            <input
              value={interviewDraft.location}
              onChange={(event) => setInterviewDraft({ ...interviewDraft, location: event.target.value })}
            />
          </label>
          <label className="wide-field">
            Meeting URL
            <input
              type="url"
              value={interviewDraft.meeting_url}
              onChange={(event) => setInterviewDraft({ ...interviewDraft, meeting_url: event.target.value })}
            />
          </label>
          <div className="form-actions wide-field">
            <button type="submit" disabled={saving}>{saving ? "Saving..." : editingInterview ? "Save interview" : "Add interview"}</button>
            {editingInterview && (
              <button className="secondary" type="button" onClick={() => {
                setEditingInterview(null);
                setInterviewDraft(emptyInterview);
              }}>Cancel</button>
            )}
          </div>
        </form>
        {interviews.length === 0 ? (
          <p className="empty">No interviews for this application.</p>
        ) : (
          <div className="application-list">
            {interviews.map((interview) => (
              <article className="application-card" key={interview.id}>
                <div>
                  <strong>{new Date(interview.scheduled_at).toLocaleString()}</strong>
                  <p>{interview.status}{interview.interview_type ? ` - ${interview.interview_type}` : ""}</p>
                </div>
                <div className="card-actions">
                  <button type="button" onClick={() => {
                    setEditingInterview(interview.id);
                    setInterviewDraft({
                      scheduled_at: toLocalDateTime(interview.scheduled_at),
                      status: interview.status,
                      interview_type: interview.interview_type ?? "",
                      location: interview.location ?? "",
                      meeting_url: interview.meeting_url ?? "",
                    });
                  }}>Edit</button>
                  <button className="danger" type="button" onClick={() => removeInterview(interview)}>Delete</button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h3>Deadlines</h3>
        <form className="resource-form" onSubmit={saveDeadline}>
          <label>
            Title
            <input
              value={deadlineDraft.title}
              onChange={(event) => setDeadlineDraft({ ...deadlineDraft, title: event.target.value })}
              required
            />
          </label>
          <label>
            Due at
            <input
              type="datetime-local"
              value={deadlineDraft.due_at}
              onChange={(event) => setDeadlineDraft({ ...deadlineDraft, due_at: event.target.value })}
              required
            />
          </label>
          <label className="wide-field">
            Description
            <textarea
              rows="3"
              value={deadlineDraft.description}
              onChange={(event) => setDeadlineDraft({ ...deadlineDraft, description: event.target.value })}
            />
          </label>
          <div className="form-actions wide-field">
            <button type="submit" disabled={saving}>{saving ? "Saving..." : editingDeadline ? "Save deadline" : "Add deadline"}</button>
            {editingDeadline && (
              <button className="secondary" type="button" onClick={() => {
                setEditingDeadline(null);
                setDeadlineDraft(emptyDeadline);
              }}>Cancel</button>
            )}
          </div>
        </form>
        {deadlines.length === 0 ? (
          <p className="empty">No deadlines for this application.</p>
        ) : (
          <div className="application-list">
            {deadlines.map((deadline) => (
              <article className="application-card" key={deadline.id}>
                <div>
                  <strong>{deadline.title}</strong>
                  <p>{new Date(deadline.due_at).toLocaleString()}</p>
                  {deadline.description && <p>{deadline.description}</p>}
                </div>
                <div className="card-actions">
                  <button type="button" onClick={() => {
                    setEditingDeadline(deadline.id);
                    setDeadlineDraft({
                      title: deadline.title,
                      due_at: toLocalDateTime(deadline.due_at),
                      description: deadline.description ?? "",
                    });
                  }}>Edit</button>
                  <button className="danger" type="button" onClick={() => removeDeadline(deadline)}>Delete</button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h3>Personal notes</h3>
        <form className="resource-form" onSubmit={saveNote}>
          <label className="wide-field">
            Note
            <textarea
              rows="3"
              value={noteDraft.content}
              onChange={(event) => setNoteDraft({ content: event.target.value })}
              required
            />
          </label>
          <div className="form-actions wide-field">
            <button type="submit" disabled={saving}>{saving ? "Saving..." : editingNote ? "Save note" : "Add note"}</button>
            {editingNote && (
              <button className="secondary" type="button" onClick={() => {
                setEditingNote(null);
                setNoteDraft(emptyNote);
              }}>Cancel</button>
            )}
          </div>
        </form>
        {notes.length === 0 ? (
          <p className="empty">No notes for this application.</p>
        ) : (
          <div className="application-list">
            {notes.map((note) => (
              <article className="application-card" key={note.id}>
                <p>{note.content}</p>
                <div className="card-actions">
                  <button type="button" onClick={() => {
                    setEditingNote(note.id);
                    setNoteDraft({ content: note.content });
                  }}>Edit</button>
                  <button className="danger" type="button" onClick={() => removeNote(note)}>Delete</button>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h3>Required skills</h3>
        <form className="form-actions" onSubmit={addSkill}>
          <label>
            Skill
            <select value={skillId} onChange={(event) => setSkillId(event.target.value)} required>
              <option value="">Select a skill</option>
              {availableSkills.map((skill) => (
                <option key={skill.id} value={skill.id}>{skill.name}</option>
              ))}
            </select>
          </label>
          <button type="submit" disabled={saving || availableSkills.length === 0}>Add skill</button>
        </form>
        {associations.length === 0 ? (
          <p className="empty">No skills associated with this application.</p>
        ) : (
          <ul className="summary-list">
            {associations.map((association) => {
              const skill = skills.find((item) => item.id === association.skill_id);
              return (
                <li key={association.skill_id}>
                  <span>{skill?.name ?? "Unknown skill"}</span>
                  <button className="danger" type="button" onClick={() => removeSkill(association)}>Remove</button>
                </li>
              );
            })}
          </ul>
        )}
        {!loading && skills.length === 0 && <p className="empty">Create skills before associating them.</p>}
      </section>
    </div>
  );
}

export default ApplicationRelatedResources;
