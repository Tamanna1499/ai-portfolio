export type Role = "user" | "assistant";

export interface Message {
  id: string;
  role: Role;
  content: string;
}

export interface Suggestion {
  icon: "code" | "briefcase" | "sparkles" | "mail";
  title: string;
  prompt: string;
}

export interface MatchResult {
  score: number;
  matched_skills: string[];
  missing_skills: string[];
  summary: string;
  candidate_name: string | null;
  experience_requirement_met: boolean | null;
}

export interface Conversation {
  id: string;
  visitor_id: string;
  title: string | null;
  created_at: string;
  updated_at: string;
}