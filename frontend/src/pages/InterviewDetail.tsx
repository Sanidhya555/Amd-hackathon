import { useParams } from "react-router-dom";
import { useEffect, useState } from "react";
import AppLayout from "../components/layout/AppLayout";
import Card from "../components/ui/Card";
import Tabs from "../components/ui/Tabs";
import api from "../lib/api";

export default function InterviewDetail() {
  const { interviewId } = useParams();
  const [interview, setInterview] = useState<any>(null);
  const [active, setActive] = useState("Insights");

  useEffect(() => {
    const load = async () => {
      const res = await api.get(`/interviews/${interviewId}`);
      setInterview(res.data);
    };
    load();
  }, [interviewId]);

  if (!interview) return null;

  return (
    <AppLayout title={interview.filename}>
      <Card>
        <Tabs
          tabs={["Insights", "PRD", "Transcript"]}
          active={active}
          setActive={setActive}
        />

        {active === "Insights" &&
          interview.insights?.map((i: any) => (
            <div key={i.id} style={{ marginBottom: 16 }}>
              <strong>{i.theme}</strong>
              <p>{i.quote}</p>
            </div>
          ))}

        {active === "PRD" && (
          <pre>{interview.prd?.content}</pre>
        )}

        {active === "Transcript" && (
          <pre>{interview.transcript}</pre>
        )}
      </Card>
    </AppLayout>
  );
}