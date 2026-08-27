function SummaryCards({ data, loading, error }) {
  if (loading && !data) {
    return (
      <div className="summary-grid">
        {[1, 2, 3, 4, 5].map((item) => (
          <div className="summary-card loading-card" key={item}>
            Loading...
          </div>
        ))}
      </div>
    );
  }

  if (error) {
    return (
      <div className="widget-error">
        {error}
      </div>
    );
  }

  if (!data) {
    return (
      <div className="empty-state">
        No data available
      </div>
    );
  }

  const totalTokens =
    Number(data.total_tokens || 0);

  const requests =
    Number(data.total_requests || 0);

  const avgTokens =
    requests > 0
      ? Math.round(totalTokens / requests)
      : 0;

  return (
    <div className="summary-grid">

      <div className="summary-card">
        <span>Total Requests</span>
        <strong>
          {requests.toLocaleString()}
        </strong>
      </div>

      <div className="summary-card">
        <span>Total Tokens</span>
        <strong>
          {totalTokens.toLocaleString()}
        </strong>

        <small>
          Prompt:{" "}
          {Number(data.prompt_tokens || 0).toLocaleString()}
          {" | "}
          Completion:{" "}
          {Number(
            data.completion_tokens || 0
          ).toLocaleString()}
        </small>
      </div>

      <div className="summary-card">
        <span>Total Cost</span>
        <strong>
          ${Number(data.total_cost || 0).toFixed(4)}
        </strong>
      </div>

      <div className="summary-card">
        <span>Error Rate</span>
        <strong>
          {Number(data.error_rate || 0).toFixed(2)}%
        </strong>
      </div>

      <div className="summary-card">
        <span>Avg Tokens / Request</span>
        <strong>
          {avgTokens.toLocaleString()}
        </strong>
      </div>

    </div>
  );
}

export default SummaryCards;