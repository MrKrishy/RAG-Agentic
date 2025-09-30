import SuggestionPanel from "./SuggestionPanel";

interface ClauseCardProps {
  title: string;
  riskLevel: string;
  riskScore: number;
  content: string;
}

const ClauseCard = ({ title, riskLevel, riskScore, content }: ClauseCardProps) => {
  return (
    <article>
      <header>
        <h3>{title}</h3>
        <p>{riskLevel.toUpperCase()} · Score {riskScore}</p>
      </header>
      <p>{content}</p>
      <SuggestionPanel clauseId={title} />
    </article>
  );
};

export default ClauseCard;
