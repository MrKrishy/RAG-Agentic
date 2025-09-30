interface SuggestionPanelProps {
  clauseId: string;
}

const SuggestionPanel = ({ clauseId }: SuggestionPanelProps) => {
  return (
    <footer>
      <button type="button">Accept</button>
      <button type="button">Reject</button>
      <p>Decide on clause: {clauseId}</p>
    </footer>
  );
};

export default SuggestionPanel;
