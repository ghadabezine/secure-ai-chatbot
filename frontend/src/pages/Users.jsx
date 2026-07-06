import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import {
  CLEARANCE_OPTIONS,
  ROLE_OPTIONS,
  createUser,
  fetchUsers,
  updateUser,
} from "../api/users.js";

const EMPTY_FORM = {
  username: "",
  password: "",
  role: "employee",
  clearance_level: "internal",
  can_ask_sensitive: false,
};

export default function Users() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [createForm, setCreateForm] = useState(EMPTY_FORM);
  const [creating, setCreating] = useState(false);
  const [editingUser, setEditingUser] = useState(null);
  const [editForm, setEditForm] = useState({});
  const [savingEdit, setSavingEdit] = useState(false);

  useEffect(() => {
    loadUsers();
  }, []);

  async function loadUsers() {
    setLoading(true);
    setError("");
    try {
      const data = await fetchUsers();
      setUsers(data.users || []);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handleCreate(event) {
    event.preventDefault();
    setCreating(true);
    setError("");
    setMessage("");

    try {
      await createUser(createForm);
      setMessage(`User "${createForm.username}" created.`);
      setCreateForm(EMPTY_FORM);
      await loadUsers();
    } catch (err) {
      setError(err.message);
    } finally {
      setCreating(false);
    }
  }

  function startEdit(user) {
    setEditingUser(user.username);
    setEditForm({
      role: user.role,
      clearance_level: user.clearance_level,
      can_ask_sensitive: user.can_ask_sensitive,
      is_active: user.is_active,
      password: "",
    });
  }

  async function handleSaveEdit(event) {
    event.preventDefault();
    if (!editingUser) return;

    setSavingEdit(true);
    setError("");
    setMessage("");

    const payload = {
      role: editForm.role,
      clearance_level: editForm.clearance_level,
      can_ask_sensitive: editForm.can_ask_sensitive,
      is_active: editForm.is_active,
    };

    if (editForm.password?.trim()) {
      payload.password = editForm.password;
    }

    try {
      await updateUser(editingUser, payload);
      setMessage(`User "${editingUser}" updated.`);
      setEditingUser(null);
      await loadUsers();
    } catch (err) {
      setError(err.message);
    } finally {
      setSavingEdit(false);
    }
  }

  return (
    <div className="dashboard">
      <Navbar />

      <div className="dashboard-content users-page">
        <div className="page-header">
          <div>
            <h1>User Management</h1>
            <p className="page-subtitle">
              Create accounts, assign clearance levels, and control sensitive-question access.
            </p>
          </div>
          <button type="button" className="secondary-button" onClick={loadUsers}>
            Refresh
          </button>
        </div>

        {message && <div className="status-banner">{message}</div>}
        {error && <div className="error-banner">{error}</div>}

        <section className="users-grid">
          <div className="panel-card">
            <h2>Create user</h2>
            <form className="user-form" onSubmit={handleCreate}>
              <label>
                Username
                <input
                  value={createForm.username}
                  onChange={(e) =>
                    setCreateForm({ ...createForm, username: e.target.value })
                  }
                  placeholder="e.g. ghada"
                  required
                />
              </label>

              <label>
                Password
                <input
                  type="password"
                  value={createForm.password}
                  onChange={(e) =>
                    setCreateForm({ ...createForm, password: e.target.value })
                  }
                  minLength={8}
                  required
                />
              </label>

              <label>
                Role
                <select
                  value={createForm.role}
                  onChange={(e) =>
                    setCreateForm({ ...createForm, role: e.target.value })
                  }
                >
                  {ROLE_OPTIONS.map((role) => (
                    <option key={role} value={role}>
                      {role}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Clearance
                <select
                  value={createForm.clearance_level}
                  onChange={(e) =>
                    setCreateForm({
                      ...createForm,
                      clearance_level: e.target.value,
                    })
                  }
                >
                  {CLEARANCE_OPTIONS.map((level) => (
                    <option key={level} value={level}>
                      {level}
                    </option>
                  ))}
                </select>
              </label>

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={createForm.can_ask_sensitive}
                  onChange={(e) =>
                    setCreateForm({
                      ...createForm,
                      can_ask_sensitive: e.target.checked,
                    })
                  }
                />
                Allow sensitive questions (salary, SSN, etc.)
              </label>

              <button type="submit" className="primary-button" disabled={creating}>
                {creating ? "Creating..." : "Create user"}
              </button>
            </form>
          </div>

          <div className="panel-card panel-wide">
            <h2>All users ({users.length})</h2>

            {loading && <p>Loading users...</p>}

            {!loading && users.length === 0 && (
              <p className="empty-documents">No users found.</p>
            )}

            {!loading && users.length > 0 && (
              <div className="users-table-wrap">
                <table className="users-table">
                  <thead>
                    <tr>
                      <th>Username</th>
                      <th>Role</th>
                      <th>Clearance</th>
                      <th>Sensitive</th>
                      <th>Status</th>
                      <th>Actions</th>
                    </tr>
                  </thead>
                  <tbody>
                    {users.map((user) => (
                      <tr key={user.username} className={!user.is_active ? "row-inactive" : ""}>
                        <td>{user.username}</td>
                        <td>
                          <span className={`role-badge role-${user.role}`}>{user.role}</span>
                        </td>
                        <td>
                          <span className={`classification-tag tag-${user.clearance_level}`}>
                            {user.clearance_level}
                          </span>
                        </td>
                        <td>{user.can_ask_sensitive ? "Yes" : "No"}</td>
                        <td>{user.is_active ? "Active" : "Inactive"}</td>
                        <td>
                          <button
                            type="button"
                            className="secondary-button table-action"
                            onClick={() => startEdit(user)}
                          >
                            Edit
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </section>

        {editingUser && (
          <section className="panel-card edit-panel">
            <h2>Edit user: {editingUser}</h2>
            <form className="user-form" onSubmit={handleSaveEdit}>
              <label>
                Role
                <select
                  value={editForm.role}
                  onChange={(e) => setEditForm({ ...editForm, role: e.target.value })}
                >
                  {ROLE_OPTIONS.map((role) => (
                    <option key={role} value={role}>
                      {role}
                    </option>
                  ))}
                </select>
              </label>

              <label>
                Clearance
                <select
                  value={editForm.clearance_level}
                  onChange={(e) =>
                    setEditForm({ ...editForm, clearance_level: e.target.value })
                  }
                >
                  {CLEARANCE_OPTIONS.map((level) => (
                    <option key={level} value={level}>
                      {level}
                    </option>
                  ))}
                </select>
              </label>

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={editForm.can_ask_sensitive}
                  onChange={(e) =>
                    setEditForm({
                      ...editForm,
                      can_ask_sensitive: e.target.checked,
                    })
                  }
                />
                Allow sensitive questions
              </label>

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={editForm.is_active}
                  onChange={(e) =>
                    setEditForm({ ...editForm, is_active: e.target.checked })
                  }
                />
                Account active
              </label>

              <label>
                Reset password (optional)
                <input
                  type="password"
                  value={editForm.password}
                  onChange={(e) =>
                    setEditForm({ ...editForm, password: e.target.value })
                  }
                  placeholder="Leave blank to keep current password"
                  minLength={8}
                />
              </label>

              <div className="form-actions">
                <button type="submit" className="primary-button" disabled={savingEdit}>
                  {savingEdit ? "Saving..." : "Save changes"}
                </button>
                <button
                  type="button"
                  className="secondary-button"
                  onClick={() => setEditingUser(null)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </section>
        )}
      </div>
    </div>
  );
}
