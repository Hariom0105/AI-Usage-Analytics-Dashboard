import { useEffect, useState } from "react";
import api from "../api.js";

import SummaryCards from "../components/SummaryCards";
import TokenChart from "../components/TokenChart";
import ModelBreakdown from "../components/ModelBreakdown";
import ActivityLog from "../components/ActivityLog";

function Dashboard({ onLogout }) {
  const getInitialParams = () => {
    const params = new URLSearchParams(window.location.search);

    return {
      days: Number(params.get("days")) || 7,
      modelId: params.get("model_id") || "",
    };
  };

  const initial = getInitialParams();

  const [days, setDays] = useState(initial.days);
  const [modelId, setModelId] = useState(initial.modelId);
  const [models, setModels] = useState([]);
  const [summary, setSummary] = useState(null);
  const [timeseries, setTimeseries] = useState([]);
  const [breakdown, setBreakdown] = useState([]);
  const [activity, setActivity] = useState(null);
  const [activityLoadingMore, setActivityLoadingMore] = useState(false);
  const [loading, setLoading] = useState({
    summary: false,
    timeseries: false,
    breakdown: false,
    activity: false,
  });
  const [errors, setErrors] = useState({});

  useEffect(() => {
    const query = new URLSearchParams();
    query.set("days", days);

    if (modelId) query.set("model_id", modelId);

    window.history.pushState(
      {},
      "",
      `${window.location.pathname}?${query.toString()}`
    );
  }, [days, modelId]);

  useEffect(() => {
    const controller = new AbortController();

    api
      .get("/models", { signal: controller.signal })
      .then((response) => setModels(response.data))
      .catch((error) => {
        if (error.name !== "CanceledError") {
          console.error("Model loading failed:", error);
        }
      });

    return () => controller.abort();
  }, []);

  useEffect(() => {
    const controllers = {
      summary: new AbortController(),
      timeseries: new AbortController(),
      breakdown: new AbortController(),
      activity: new AbortController(),
    };

    setLoading({
      summary: true,
      timeseries: true,
      breakdown: true,
      activity: true,
    });

    setErrors({});

    const query = {
      days,
      ...(modelId ? { model_id: modelId } : {}),
    };

    api
      .get("/analytics/summary", {
        params: query,
        signal: controllers.summary.signal,
      })
      .then((res) => setSummary(res.data))
      .catch((err) => {
        if (err.name !== "CanceledError") {
          setErrors((prev) => ({ ...prev, summary: "Unable to load summary" }));
        }
      })
      .finally(() => {
        setLoading((prev) => ({ ...prev, summary: false }));
      });

    api
      .get("/analytics/timeseries", {
        params: query,
        signal: controllers.timeseries.signal,
      })
      .then((res) => setTimeseries(res.data))
      .catch((err) => {
        if (err.name !== "CanceledError") {
          setErrors((prev) => ({ ...prev, timeseries: "Unable to load chart" }));
        }
      })
      .finally(() => {
        setLoading((prev) => ({ ...prev, timeseries: false }));
      });

    api
      .get("/analytics/breakdown", {
        params: query,
        signal: controllers.breakdown.signal,
      })
      .then((res) => setBreakdown(res.data))
      .catch((err) => {
        if (err.name !== "CanceledError") {
          setErrors((prev) => ({
            ...prev,
            breakdown: "Unable to load model breakdown",
          }));
        }
      })
      .finally(() => {
        setLoading((prev) => ({ ...prev, breakdown: false }));
      });

    api
      .get("/analytics/activity", {
        params: {
          days,
          ...(modelId ? { model_id: modelId } : {}),
          limit: 50,
        },
        signal: controllers.activity.signal,
      })
      .then((res) => setActivity(res.data))
      .catch((err) => {
        if (err.name !== "CanceledError") {
          setErrors((prev) => ({ ...prev, activity: "Unable to load activity" }));
        }
      })
      .finally(() => {
        setLoading((prev) => ({ ...prev, activity: false }));
      });

    return () => {
      Object.values(controllers).forEach((controller) => controller.abort());
    };
  }, [days, modelId]);

  const handleNextActivityPage = async (cursor) => {
    if (!cursor || activityLoadingMore) {
      return;
    }

    setActivityLoadingMore(true);

    try {
      const response = await api.get("/analytics/activity", {
        params: {
          days,
          ...(modelId ? { model_id: modelId } : {}),
          cursor,
          limit: 50,
        },
      });

      setActivity((prev) => {
        if (!prev) {
          return response.data;
        }

        return {
          ...response.data,
          items: [...prev.items, ...response.data.items],
        };
      });
    } catch (error) {
      if (error.name !== "CanceledError") {
        console.error("Failed to load more activity:", error);
      }
    } finally {
      setActivityLoadingMore(false);
    }
  };

  return (
    <div className="dashboard">
      <header className="dashboard-header">
        <div className="brand-section">
          <div className="brand-icon">AI</div>

          <div>
            <h1>AI Usage Analytics</h1>
            <p>Monitor AI consumption, costs and platform activity</p>
          </div>
        </div>

        <button className="logout-btn" onClick={onLogout}>
          Logout
        </button>
      </header>

      <section className="filter-panel">
        <div className="filter-title">
          <span className="filter-icon">⚙</span>

          <div>
            <strong>Dashboard Filters</strong>
            <small>Update all analytics views</small>
          </div>
        </div>

        <div className="filter-controls">
          <div className="filter-group">
            <label>Date Range</label>
            <select value={days} onChange={(e) => setDays(Number(e.target.value))}>
              <option value={7}>Last 7 Days</option>
              <option value={30}>Last 30 Days</option>
              <option value={90}>Last 90 Days</option>
            </select>
          </div>

          <div className="filter-group">
            <label>AI Model</label>
            <select value={modelId} onChange={(e) => setModelId(e.target.value)}>
              <option value="">All Models</option>
              {models.map((model) => (
                <option key={model.id} value={model.id}>
                  {model.name}
                </option>
              ))}
            </select>
          </div>
        </div>
      </section>

      <div className="section-heading">
        <div>
          <h2>Overview</h2>
          <p>Key usage metrics for the selected period</p>
        </div>
      </div>

      <SummaryCards
        data={summary}
        loading={loading.summary}
        error={errors.summary}
      />

      <div className="dashboard-grid">
        <section className="panel chart-panel">
          <div className="panel-header">
            <div>
              <h2>Tokens Over Time</h2>
              <p>Token consumption during the selected period</p>
            </div>
            <span className="panel-badge">{days} days</span>
          </div>

          <TokenChart
            data={timeseries}
            loading={loading.timeseries}
            error={errors.timeseries}
          />
        </section>

        <section className="panel">
          <div className="panel-header">
            <div>
              <h2>Usage by Model</h2>
              <p>Model-level consumption and cost</p>
            </div>
          </div>

          <ModelBreakdown
            data={breakdown}
            loading={loading.breakdown}
            error={errors.breakdown}
          />
        </section>
      </div>

      <section className="panel activity-panel">
        <div className="panel-header">
          <div>
            <h2>Activity Log</h2>
            <p>Recent AI requests and token usage</p>
          </div>

          <span className="live-indicator">
            <span></span>
            Live Data
          </span>
        </div>

        <ActivityLog
          data={activity}
          loading={loading.activity}
          error={errors.activity}
          onNextPage={handleNextActivityPage}
          loadingMore={activityLoadingMore}
        />
      </section>

      <footer className="dashboard-footer">
        AI Usage Analytics Dashboard • Internal Platform Analytics
      </footer>
    </div>
  );
}

export default Dashboard;
