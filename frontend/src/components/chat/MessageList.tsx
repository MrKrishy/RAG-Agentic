import MessageBubble from "./MessageBubble";

interface Message {
  role: "user" | "assistant";
  content: string;
}

interface MessageListProps {
  messages: Message[];
}

const MessageList = ({ messages }: MessageListProps) => {
  return (
    <div>
      {messages.map((message, index) => (
        <MessageBubble key={`${message.role}-${index}`} {...message} />
      ))}
    </div>
  );
};

export default MessageList;
