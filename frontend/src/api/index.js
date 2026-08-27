const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const api = {
  async getSummary(days = 7, modelId = null) {
    const params = new URLSearchParams({
      days: days.toString(),
    });

    if (modelId) {
      params.append("model_id", modelId);
    }

    const response = await fetch(
      `${API_URL}/analytics/summary?${params.toString()}`
    );

    if (!response.ok) {
      throw new Error("Failed to fetch summary");
    }

    return response.json();
  },

  async getTimeseries(days = 7, modelId = null) {
    const params = new URLSearchParams({
      days: days.toString(),
    });

    if (modelId) {
      params.append("model_id", modelId);
    }

    const response = await fetch(
      `${API_URL}/analytics/timeseries?${params.toString()}`
    );

    if (!response.ok) {
      throw new Error("Failed to fetch time series");
    }

    return response.json();
  },

  async getBreakdown(days = 7) {
    const response = await fetch(
      `${API_URL}/analytics/breakdown?days=${days}`
    );

    if (!response.ok) {
      throw new Error("Failed to fetch model breakdown");
    }

    return response.json();
  },

  async getActivity(
    days = 7,
    modelId = null,
    status = null,
    limit = 50,
    cursor = null
  ) {
    const params = new URLSearchParams({
      days: days.toString(),
      limit: limit.toString(),
    });

    if (modelId) {
      params.append("model_id", modelId);
    }

    if (status) {
      params.append("status", status);
    }

    if (cursor) {
      params.append("cursor", cursor);
    }

    const response = await fetch(
      `${API_URL}/analytics/activity?${params.toString()}`
    );

    if (!response.ok) {
      throw new Error("Failed to fetch activity");
    }

    return response.json();
  },

  async getModels() {
    const response = await fetch(`${API_URL}/models`);

    if (!response.ok) {
      throw new Error("Failed to fetch models");
    }

    return response.json();
  },
};

export default api;