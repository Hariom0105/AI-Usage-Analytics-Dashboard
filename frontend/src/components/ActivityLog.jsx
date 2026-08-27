function ActivityLog({
  data,
  loading,
  onNextPage,
  loadingMore,
}) {
  if (loading && !data) {
    return (
      <div className="activity-message">
        Loading activity...
      </div>
    );
  }

  if (!data || !data.items || data.items.length === 0) {
    return (
      <div className="activity-message">
        No activity found for the selected filters.
      </div>
    );
  }

  return (
    <div>

      <div className="table-wrapper activity-table">

        <table>

          <thead>
            <tr>
              <th>Time</th>
              <th>Event ID</th>
              <th>Model</th>
              <th>Status</th>
              <th>Prompt Tokens</th>
              <th>Completion Tokens</th>
              <th>Total</th>
            </tr>
          </thead>

          <tbody>

            {data.items.map((item) => (

              <tr key={item.id}>

                <td>
                  {new Date(
                    item.timestamp
                  ).toLocaleString("en-IN")}
                </td>

                <td className="event-id">
                  {item.event_id}
                </td>

                <td>
                  {item.model}
                </td>

                <td>
                  <span
                    className={`status ${item.status}`}
                  >
                    {item.status}
                  </span>
                </td>

                <td>
                  {item.prompt_tokens == null
                    ? "-"
                    : Number(
                        item.prompt_tokens
                      ).toLocaleString()}
                </td>

                <td>
                  {item.completion_tokens == null
                    ? "-"
                    : Number(
                        item.completion_tokens
                      ).toLocaleString()}
                </td>

                <td>
                  {Number(
                    item.total_tokens
                  ).toLocaleString()}
                </td>

              </tr>

            ))}

          </tbody>

        </table>

      </div>

      {data.next_cursor && (
        <div className="pagination">

          <button
            disabled={loadingMore}
            onClick={() =>
              onNextPage(data.next_cursor)
            }
          >
            {loadingMore ? "Loading..." : "Load More"}
          </button>

        </div>
      )}

    </div>
  );
}

export default ActivityLog;
