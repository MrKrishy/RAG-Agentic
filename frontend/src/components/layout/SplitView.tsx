import { ReactNode } from "react";

interface SplitViewProps {
  left: ReactNode;
  right: ReactNode;
}

const SplitView = ({ left, right }: SplitViewProps) => {
  return (
    <div className="split-view">
      <div className="split-view__pane">{left}</div>
      <div className="split-view__pane">{right}</div>
    </div>
  );
};

export default SplitView;
