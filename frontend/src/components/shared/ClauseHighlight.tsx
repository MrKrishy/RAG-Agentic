interface ClauseHighlightProps {
  text: string;
}

const ClauseHighlight = ({ text }: ClauseHighlightProps) => {
  return <mark>{text}</mark>;
};

export default ClauseHighlight;
