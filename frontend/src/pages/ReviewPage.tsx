import ChatInterface from "../components/chat/ChatInterface";
import ClauseList from "../components/dashboard/ClauseList";
import Header from "../components/layout/Header";
import SplitView from "../components/layout/SplitView";

const ReviewPage = () => {
  return (
    <div className="app-shell">
      <Header title="Review" subtitle="Dashboard and chat working together" />
      <SplitView left={<ClauseList />} right={<ChatInterface />} />
    </div>
  );
};

export default ReviewPage;
