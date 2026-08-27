function ModelBreakdown({
  data,
  loading,
  error,
}) {
  if (loading && !data.length) {
    return <div>Loading models...</div>;
  }

  if (error) {
    return (
      <div className="widget-error">
        {error}
      </div>
    );
  }

  if (!data.length) {
    return (
      <div className="empty-state">
        No model usage found.
      </div>
    );
  }

  return (
    <div className="table-wrapper">
      <table>
        <thead>
          <tr>
            <th>Model</th>
            <th>Provider</th>
            <th>Requests</th>
            <th>Tokens</th>
            <th>Cost</th>
          </tr>
        </thead>

        <tbody>
          {data.map((item) => (
            <tr key={item.model_id}>
              <td>{item.model}</td>

              <td>{item.provider}</td>

              <td>
                {Number(
                  item.requests || 0
                ).toLocaleString()}
              </td>

              <td>
                {Number(
                  item.total_tokens || 0
                ).toLocaleString()}
              </td>

              <td>
                $
                {Number(
                  item.cost || 0
                ).toFixed(4)}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default ModelBreakdown;