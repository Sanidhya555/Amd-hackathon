import { useParams, useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import AppLayout from "../components/layout/AppLayout";
import Card from "../components/ui/Card";
import Button from "../components/ui/Button";
import api from "../lib/api";

export default function ProjectDetail() {
  const { projectId } = useParams();
  const navigate = useNavigate();
  const [project, setProject] = useState<any>(null);

  useEffect(() => {
    const load = async () => {
      const res = await api.get(`/projects/${projectId}`);
      setProject(res.data);
    };
    load();
  }, [projectId]);

  if (!project) return null;

  return (
    <AppLayout title={project.name}>

      <Card>
        <Button onClick={() => navigate(`/projects/${projectId}/upload`)}>
          Upload Interview
        </Button>
      </Card>

      <Card>
        <h2>Interviews</h2>
        {project.interviews?.map((i: any) => (
          <div
            key={i.id}
            style={{ cursor: "pointer", marginBottom: 12 }}
            onClick={() => navigate(`/interviews/${i.id}`)}
          >
            {i.filename}
          </div>
        ))}
      </Card>

    </AppLayout>
  );
}