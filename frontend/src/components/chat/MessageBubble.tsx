interface MessageBubbleProps {
  role: "user" | "assistant";
  content: string;
}

const MessageBubble = ({ role, content }: MessageBubbleProps) => {
  return (
    <div data-role={role}>
      <strong>{role === "user" ? "You" : "Assistant"}</strong>
      <p>{content}</p>
    </div>
  );
};

export default MessageBubble;
