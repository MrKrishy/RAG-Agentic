import { useState } from "react";

import ChatInput from "./ChatInput";
import MessageList from "./MessageList";

const ChatInterface = () => {
  const [messages, setMessages] = useState([
    { role: "assistant", content: "Ask me anything about the contract." },
  ]);

  const handleSend = (text: string) => {
    setMessages((current) => [...current, { role: "user", content: text }]);
  };

  return (
    <div>
      <MessageList messages={messages} />
      <ChatInput onSend={handleSend} />
    </div>
  );
};

export default ChatInterface;
