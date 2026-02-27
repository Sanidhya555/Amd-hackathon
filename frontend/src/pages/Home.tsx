import { useNavigate } from "react-router-dom";
import Button from "../components/ui/Button";

export default function Home() {
  const navigate = useNavigate();

  return (
    <div style={{
      minHeight: "100vh",
      display: "flex",
      flexDirection: "column",
      alignItems: "center",
      justifyContent: "center",
      textAlign: "center",
      padding: 40
    }}>
      <h1 style={{ fontSize: 42, marginBottom: 20 }}>
        Transform Interviews into Product Strategy
      </h1>

      <p style={{ maxWidth: 600, marginBottom: 30, color: "#6b7280" }}>
        Upload customer interviews and automatically generate
        insights, PRDs, and product documentation.
      </p>

      <Button onClick={() => navigate("/login")}>
        Get Started
      </Button>
    </div>
  );
}