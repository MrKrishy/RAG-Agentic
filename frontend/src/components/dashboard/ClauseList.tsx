import ClauseCard from "./ClauseCard";
import RiskSummary from "./RiskSummary";

const sampleClauses = [
  {
    title: "Termination",
    riskLevel: "medium",
    riskScore: 55,
    content: "Termination clause summary placeholder.",
  },
];

const ClauseList = () => {
  return (
    <div>
      <RiskSummary high={1} medium={2} low={3} />
      {sampleClauses.map((clause) => (
        <ClauseCard key={clause.title} {...clause} />
      ))}
    </div>
  );
};

export default ClauseList;
