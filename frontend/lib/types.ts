export type SimulationStatus = "pending" | "running" | "completed" | "failed";
export type TargetType = "phone" | "url";
export type Scenario = "sales_demo" | "support_call" | "onboarding";

export type SimulationListItem = {
  simulation_id: string;
  persona_name: string;
  target_type: TargetType;
  target_value: string;
  scenario: string;
  status: SimulationStatus;
  created_at: string;
  started_at?: string | null;
  completed_at?: string | null;
  bolna_agent_id?: string | null;
  bolna_call_id?: string | null;
};

export type SimulationDetail = SimulationListItem & {
  outcome?: any;
  metrics?: any;
  live?: {
    current_duration: number;
    live_frustration_score: number;
    last_event?: string | null;
  };
};

export type EventItem = {
  simulation_id: string;
  event_type: string;
  timestamp: string;
  sequence_number: number;
  data: any;
};

export type TranscriptTurn = {
  simulation_id: string;
  turn_number: number;
  speaker: string;
  text: string;
  timestamp: string;
};

export type Report = {
  simulation_id: string;
  executive_summary: string;
  frustration_score: number;
  frustration_timeline: Array<{ time: string; event: string; score: number }>;
  key_insights: string[];
  recommendations: string[];
  transcript: TranscriptTurn[];
  friction_points: Array<{ type: string; severity: string; transcript_excerpt: string }>;
};
