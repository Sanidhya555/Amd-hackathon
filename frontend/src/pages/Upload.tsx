import { useParams } from "react-router-dom";
import AppLayout from "../components/layout/AppLayout";
import api from "../lib/api";

export default function Upload() {
  const { projectId } = useParams();

  const uploadFile = async (file: File) => {
    const formData = new FormData();
    formData.append("file", file);

    await api.post(`/projects/${projectId}/interviews`, formData);
    alert("Upload successful");
  };

  return (
    <AppLayout title="Upload Interview">

      <div className="card"
        style={{
          border: "2px dashed var(--border)",
          borderRadius: 20,
          padding: 80,
          textAlign: "center"
        }}
        onDragOver={(e) => e.preventDefault()}
        onDrop={(e) => {
          e.preventDefault();
          uploadFile(e.dataTransfer.files[0]);
        }}
      >
        <h2 style={{ marginBottom: 10 }}>
          Drag & Drop Interview Audio
        </h2>

        <p style={{ marginBottom: 20 }}>
          Supports .mp3, .wav
        </p>

        <button
          className="button"
          onClick={() =>
            document.getElementById("fileInput")?.click()
          }
        >
          Browse Files
        </button>

        <input
          id="fileInput"
          type="file"
          style={{ display: "none" }}
          onChange={(e) => {
            if (e.target.files) {
              uploadFile(e.target.files[0]);
            }
          }}
        />
      </div>

    </AppLayout>
  );
}