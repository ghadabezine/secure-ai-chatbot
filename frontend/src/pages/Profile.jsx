import { useEffect, useState } from "react";
import Navbar from "../components/Navbar.jsx";
import { changePassword, fetchMe } from "../api/authApi.js";
import { saveUserProfile } from "../utils/authStorage.js";

const CAPABILITY_LABELS = {
  can_chat: "Use chat",
  can_upload_documents: "Upload documents",
  can_delete_documents: "Delete documents",
  can_view_dashboard: "View security dashboard",
  can_manage_users: "Manage users",
  can_ask_sensitive: "Ask sensitive questions",
};

export default function Profile() {
  const [profile, setProfile] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");
  const [passwordForm, setPasswordForm] = useState({
    current_password: "",
    new_password: "",
    confirm_password: "",
  });
  const [changingPassword, setChangingPassword] = useState(false);

  useEffect(() => {
    loadProfile();
  }, []);

  async function loadProfile() {
    setLoading(true);
    setError("");
    try {
      const data = await fetchMe();
      setProfile(data);
      saveUserProfile(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  async function handlePasswordChange(event) {
    event.preventDefault();
    setError("");
    setMessage("");

    if (passwordForm.new_password !== passwordForm.confirm_password) {
      setError("New passwords do not match.");
      return;
    }

    setChangingPassword(true);
    try {
      await changePassword(
        passwordForm.current_password,
        passwordForm.new_password
      );
      setMessage("Password updated successfully.");
      setPasswordForm({
        current_password: "",
        new_password: "",
        confirm_password: "",
      });
    } catch (err) {
      setError(err.message);
    } finally {
      setChangingPassword(false);
    }
  }

  return (
    <div className="dashboard">
      <Navbar />

      <div className="dashboard-content profile-page">
        <h1>My Profile</h1>
        <p className="page-subtitle">Your account, clearance level, and permissions.</p>

        {loading && <p>Loading profile...</p>}
        {error && <div className="error-banner">{error}</div>}
        {message && <div className="status-banner">{message}</div>}

        {profile && (
          <div className="profile-grid">
            <section className="panel-card">
              <h2>Account</h2>
              <dl className="profile-details">
                <div>
                  <dt>Username</dt>
                  <dd>{profile.username}</dd>
                </div>
                <div>
                  <dt>Role</dt>
                  <dd>
                    <span className={`role-badge role-${profile.role}`}>
                      {profile.role}
                    </span>
                  </dd>
                </div>
                <div>
                  <dt>Clearance</dt>
                  <dd>
                    <span className={`classification-tag tag-${profile.clearance_level}`}>
                      {profile.clearance_level}
                    </span>
                  </dd>
                </div>
                <div>
                  <dt>Status</dt>
                  <dd>{profile.is_active ? "Active" : "Inactive"}</dd>
                </div>
              </dl>
            </section>

            <section className="panel-card">
              <h2>Permissions</h2>
              <ul className="capabilities-list">
                {Object.entries(profile.capabilities).map(([key, allowed]) => (
                  <li key={key} className={allowed ? "cap-yes" : "cap-no"}>
                    <span>{CAPABILITY_LABELS[key] || key}</span>
                    <strong>{allowed ? "Allowed" : "Denied"}</strong>
                  </li>
                ))}
              </ul>
              <p className="panel-hint">
                Document access is limited to your clearance level and below.
                Sensitive questions require explicit permission.
              </p>
            </section>

            <section className="panel-card">
              <h2>Change password</h2>
              <form className="user-form" onSubmit={handlePasswordChange}>
                <label>
                  Current password
                  <input
                    type="password"
                    value={passwordForm.current_password}
                    onChange={(e) =>
                      setPasswordForm({
                        ...passwordForm,
                        current_password: e.target.value,
                      })
                    }
                    required
                  />
                </label>
                <label>
                  New password
                  <input
                    type="password"
                    value={passwordForm.new_password}
                    onChange={(e) =>
                      setPasswordForm({
                        ...passwordForm,
                        new_password: e.target.value,
                      })
                    }
                    minLength={8}
                    required
                  />
                </label>
                <label>
                  Confirm new password
                  <input
                    type="password"
                    value={passwordForm.confirm_password}
                    onChange={(e) =>
                      setPasswordForm({
                        ...passwordForm,
                        confirm_password: e.target.value,
                      })
                    }
                    minLength={8}
                    required
                  />
                </label>
                <button
                  type="submit"
                  className="primary-button"
                  disabled={changingPassword}
                >
                  {changingPassword ? "Updating..." : "Update password"}
                </button>
              </form>
            </section>
          </div>
        )}
      </div>
    </div>
  );
}
