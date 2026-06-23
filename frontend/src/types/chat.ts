export type RetrievedSchemaContext = {
  source: string;
  content: string;
  score?: number;
};

export type VisualizationRecommendation = {
  type: string;
  title: string;
  x_axis?: string;
  y_axis?: string;
  reason: string;
};

export type ChatResponse = {
  conversation_id: string;
  user_question: string;
  retrieved_schema_context: RetrievedSchemaContext[];
  generated_oracle_sql: string;
  query_result: Record<string, unknown>[];
  business_insight: string;
  visualization_recommendation: VisualizationRecommendation;
  execution_time_ms: number;
};
