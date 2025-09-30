import Header from "../components/layout/Header";
import SplitView from "../components/layout/SplitView";

const HomePage = () => {
  return (
    <div className="app-shell">
      <Header title="Agentic V3" subtitle="Upload and review contracts" />
      <SplitView left={<div>Upload UI coming soon.</div>} right={<div>Select a contract to review.</div>} />
    </div>
  );
};

export default HomePage;
