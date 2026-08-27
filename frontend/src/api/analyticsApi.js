import axios from "axios";

const API_URL = "http://127.0.0.1:8000";

export const getSummary = async (days, modelId = null) => {
  const response = await axios.get(
    `${API_URL}/analytics/summary`,
    {
      params: {
        days,
        model_id: modelId || undefined,
      },
    }
  );

  return response.data;
};


export const getTimeseries = async (days, modelId = null) => {
  const response = await axios.get(
    `${API_URL}/analytics/timeseries`,
    {
      params: {
        days,
        model_id: modelId || undefined,
      },
    }
  );

  return response.data;
};


export const getBreakdown = async (days, modelId = null) => {
  const response = await axios.get(
    `${API_URL}/analytics/breakdown`,
    {
      params: {
        days,
        model_id: modelId || undefined,
      },
    }
  );

  return response.data;
};


export const getActivity = async (
  days,
  modelId = null,
  status = null,
  cursor = null
) => {

  const response = await axios.get(
    `${API_URL}/analytics/activity`,
    {
      params: {
        days,
        model_id: modelId || undefined,
        status: status || undefined,
        cursor: cursor || undefined,
        limit: 50,
      },
    }
  );

  return response.data;
};