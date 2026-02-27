import { useAuthStore } from "../../store/authStore";

export default function Header({ title }: { title: string }) {
  const user = useAuthStore((s) => s.user);
  const initial = user?.full_name?.[0]?.toUpperCase() || "U";

  return (
    <header className="header">
      <h1>{title}</h1>
      <div className="avatar">{initial}</div>
    </header>
  );
}