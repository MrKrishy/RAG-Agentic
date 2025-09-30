interface RiskSummaryProps {
  high: number;
  medium: number;
  low: number;
}

const RiskSummary = ({ high, medium, low }: RiskSummaryProps) => {
  return (
    <section>
      <h2>Risk Summary</h2>
      <ul>
        <li>High: {high}</li>
        <li>Medium: {medium}</li>
        <li>Low: {low}</li>
      </ul>
    </section>
  );
};

export default RiskSummary;
