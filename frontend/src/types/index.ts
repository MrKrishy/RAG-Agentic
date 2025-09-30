export interface Clause {
  id: string;
  title: string;
  riskLevel: "low" | "medium" | "high";
  riskScore: number;
  content: string;
}

export interface Message {
  role: "user" | "assistant";
  content: string;
}
