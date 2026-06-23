import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import {
  Bar,
  BarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ask } from './api/client';
import type { ChatResponse } from './types/chat';
import './style.css';

function App() {
  const [question, setQuestion] = useState(
    'What is the average salary by department?',
  );
  const [responses, setResponses] = useState<ChatResponse[]>([]);
  const [loading, setLoading] = useState(false);

  const latestResponse = responses.at(-1);

  async function sendQuestion() {
    setLoading(true);

    try {
      const response = await ask(question, latestResponse?.conversation_id);
      setResponses([...responses, response]);
    } catch (error) {
      alert(error instanceof Error ? error.message : String(error));
    } finally {
      setLoading(false);
    }
  }

  return (
    <main>
      <section className="hero">
        <h1>RAG Oracle Chatbot</h1>
        <p>
          Ask business questions in natural language. Review grounded schema
          context, generated Oracle SQL, results, insights, and chart
          recommendations.
        </p>
      </section>

      <section className="grid">
        <div className="card chat">
          <div className="messages">
            {responses.map((item, index) => (
              <article key={`${item.conversation_id}-${index}`}>
                <b>You:</b> {item.user_question}
                <br />
                <b>AI:</b> {item.business_insight}
              </article>
            ))}
          </div>

          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
          />
          <button onClick={sendQuestion} disabled={loading}>
            {loading ? 'Thinking...' : 'Ask Oracle'}
          </button>
        </div>

        <div className="card">
          <h2>Generated SQL</h2>
          <pre>{latestResponse?.generated_oracle_sql ?? 'No query yet'}</pre>

          <h2>Explain Query</h2>
          <p>
            <b>Execution:</b> {latestResponse?.execution_time_ms.toFixed(1) ?? 0}{' '}
            ms
          </p>
          <p>
            <b>Context:</b>
          </p>
          <ul>
            {latestResponse?.retrieved_schema_context.map((context) => (
              <li key={context.source}>
                {context.source}: {context.content}
              </li>
            ))}
          </ul>
        </div>
      </section>

      <section className="card">
        <h2>Results</h2>
        <button onClick={() => exportCsv(latestResponse?.query_result ?? [])}>
          Export CSV
        </button>
        <ResultsTable rows={latestResponse?.query_result ?? []} />
      </section>

      <section className="card">
        <h2>Visualization: {latestResponse?.visualization_recommendation.title}</h2>
        {latestResponse?.query_result?.length ? (
          <ResponsiveContainer width="100%" height={260}>
            <BarChart data={latestResponse.query_result as Record<string, unknown>[]}>
              <XAxis dataKey={latestResponse.visualization_recommendation.x_axis} />
              <YAxis />
              <Tooltip />
              <Bar
                dataKey={latestResponse.visualization_recommendation.y_axis ?? ''}
                fill="#2563eb"
              />
            </BarChart>
          </ResponsiveContainer>
        ) : (
          <p>No chart yet.</p>
        )}
      </section>
    </main>
  );
}

function ResultsTable({ rows }: { rows: Record<string, unknown>[] }) {
  if (!rows.length) {
    return <p>No results yet.</p>;
  }

  const columns = Object.keys(rows[0]);

  return (
    <table>
      <thead>
        <tr>
          {columns.map((column) => (
            <th key={column}>{column}</th>
          ))}
        </tr>
      </thead>
      <tbody>
        {rows.map((row, rowIndex) => (
          <tr key={rowIndex}>
            {columns.map((column) => (
              <td key={column}>{String(row[column])}</td>
            ))}
          </tr>
        ))}
      </tbody>
    </table>
  );
}

function exportCsv(rows: Record<string, unknown>[]) {
  if (!rows.length) {
    return;
  }

  const columns = Object.keys(rows[0]);
  const csv = [
    columns.join(','),
    ...rows.map((row) => columns.map((column) => row[column]).join(',')),
  ].join('\n');

  const anchor = document.createElement('a');
  anchor.href = URL.createObjectURL(new Blob([csv]));
  anchor.download = 'oracle-chatbot-results.csv';
  anchor.click();
}

createRoot(document.getElementById('root')!).render(<App />);
