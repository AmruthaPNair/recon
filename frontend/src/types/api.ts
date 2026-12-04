export type Decision = "allowed" | "warning" | "blocked";

export interface Policy {
  id: string;
  title: string;
  topic: string;
  rule: string;
  details: string;
}

export interface AskResponse {
  response: string;
  decision: Decision;
  warning: string | null;
  explanation: string;
  relevant_policies: Policy[];
  next_steps: string[];
  provider: "mock" | "openai";
}

export interface ActivityItem {
  question: string;
  decision: Decision;
  at: string;
}
