import { useNavigate } from "react-router-dom";
import { useAuthStore } from "../../store/authStore";

export default function Sidebar() {
  const navigate = useNavigate();
  const logout = useAuthStore((s) => s.logout);

  return (
    <aside className="sidebar">
      <div className="sidebar-title">ProductFlow</div>

      <button
        className="nav-button"
        onClick={() => navigate("/dashboard")}
      >
        Dashboard
      </button>

      <button
        className="nav-button"
        onClick={() => navigate("/")}
      >
        Home
      </button>

      <button
        className="nav-button"
        onClick={() => {
          logout();
          navigate("/login");
        }}
      >
        Logout
      </button>
    </aside>
  );
}