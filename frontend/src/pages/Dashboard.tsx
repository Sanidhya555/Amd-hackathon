import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import AppLayout from "../components/layout/AppLayout";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import Skeleton from "../components/ui/Skeleton";
import api from "../lib/api";

import {
  Chart as ChartJS,
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend,
} from "chart.js";
import { Bar } from "react-chartjs-2";

ChartJS.register(
  BarElement,
  CategoryScale,
  LinearScale,
  Tooltip,
  Legend
);

export default function Dashboard() {
  const navigate = useNavigate();
  const [projects, setProjects] = useState<any[] | null>(null);
  const [name, setName] = useState("");

  useEffect(() => {
    const load = async () => {
      const res = await api.get("/projects");
      setProjects(res.data);
    };
    load();
  }, []);

  if (!projects) {
    return (
      <AppLayout title="Dashboard">
        <Card>
          <Skeleton />
          <Skeleton />
          <Skeleton />
        </Card>
      </AppLayout>
    );
  }

  const chartData = {
    labels: projects.map((p) => p.name),
    datasets: [
      {
        label: "Interviews",
        data: projects.map((p) => p.interview_count || 0),
        backgroundColor: "#2563eb",
        borderRadius: 6,
      },
    ],
  };

  const totalInterviews = projects.reduce(
    (acc, p) => acc + (p.interview_count || 0),
    0
  );

  const createProject = async () => {
    const res = await api.post("/projects", { name });
    navigate(`/projects/${res.data.id}`);
  };

  return (
    <AppLayout title="Dashboard">

      {/* Stats */}
      <div style={{
        display: "grid",
        gridTemplateColumns: "repeat(3, 1fr)",
        gap: 20,
        marginBottom: 30
      }}>
        <Card>
          <h2>{projects.length}</h2>
          <p>Total Projects</p>
        </Card>

        <Card>
          <h2>{totalInterviews}</h2>
          <p>Total Interviews</p>
        </Card>

        <Card>
          <h2>AI Powered</h2>
          <p>Auto Insights Generated</p>
        </Card>
      </div>

      {/* Chart */}
      <Card>
        <h2 style={{ marginBottom: 20 }}>Project Analytics</h2>
        <Bar data={chartData} />
      </Card>

      {/* Create Project */}
      <Card>
        <h2>Create New Project</h2>
        <input
          className="input"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Project name"
        />
        <Button onClick={createProject}>
          Create Project
        </Button>
      </Card>

      {/* Projects List */}
      <Card>
        <h2>Your Projects</h2>
        {projects.map((p) => (
          <div
            key={p.id}
            style={{
              padding: 16,
              border: "1px solid var(--border)",
              borderRadius: 10,
              marginBottom: 12,
              cursor: "pointer"
            }}
            onClick={() => navigate(`/projects/${p.id}`)}
          >
            <strong>{p.name}</strong>
            <div style={{ color: "var(--muted)" }}>
              {p.interview_count || 0} interviews
            </div>
          </div>
        ))}
      </Card>

    </AppLayout>
  );
}