export const createChatSocket = () => {
  const socket = new WebSocket("ws://localhost:8000/api/chat/stream");
  return socket;
};
