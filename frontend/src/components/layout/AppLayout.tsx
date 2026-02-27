import "../../styles/globals.css";
import "../../styles/layout.css";
import "../../styles/components.css";
import Sidebar from "./Sidebar";
import Header from "./Header";

export default function AppLayout({
  title,
  children,
}: {
  title: string;
  children: React.ReactNode;
}) {
  return (
    <div className="app-layout">
      <Sidebar />
      <div className="main-area">
        <Header title={title} />
        <div className="content">{children}</div>
      </div>
    </div>
  );
}