import { NavLink, Outlet, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import Brand from "./Brand";
import Icon, { type IconName } from "./Icon";
import ThemeToggle from "./ThemeToggle";

interface Tab {
  to: string;
  label: string;
  icon: IconName;
  end?: boolean;
}

const CANDIDATE_TABS: Tab[] = [
  { to: "/", label: "Jobs", icon: "briefcase", end: true },
  { to: "/profile", label: "Profile", icon: "user" },
  { to: "/info", label: "About", icon: "info" },
];

const HEADHUNTER_TABS: Tab[] = [
  { to: "/", label: "Candidates", icon: "users", end: true },
  { to: "/jobs", label: "Jobs", icon: "briefcase", end: true },
  { to: "/jobs/new", label: "Add job", icon: "plus" },
  { to: "/settings", label: "Settings", icon: "settings" },
];

export default function Layout() {
  const { user, isHeadhunter, logout } = useAuth();
  const navigate = useNavigate();
  const tabs = isHeadhunter ? HEADHUNTER_TABS : CANDIDATE_TABS;

  const handleLogout = () => {
    logout();
    navigate("/login");
  };

  return (
    <>
      <nav className="app-nav">
        <NavLink to="/" className="brand">
          <Brand />
        </NavLink>
        <div className="links">
          {tabs.map((t) => (
            <NavLink key={t.to} to={t.to} end={t.end}>
              {t.label}
            </NavLink>
          ))}
        </div>
        <div className="spacer" />
        <span className="user">{user?.display_name || user?.email}</span>
        <ThemeToggle />
        <button className="btn secondary small" onClick={handleLogout}>
          Sign out
        </button>
      </nav>
      <Outlet />
      <nav className="tabbar" aria-label="Main">
        {tabs.map((t) => (
          <NavLink key={t.to} to={t.to} end={t.end}>
            <span className="ico">
              <Icon name={t.icon} />
            </span>
            {t.label}
          </NavLink>
        ))}
      </nav>
    </>
  );
}
