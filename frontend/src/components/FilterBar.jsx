import { useEffect, useState } from "react";
import api from "../api";

function FilterBar({
  days,
  setDays,
  modelId,
  setModelId,
}) {
  const [models, setModels] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadModels();
  }, []);

  const loadModels = async () => {
    try {
      const response = await api.get("/models");

      setModels(response.data);
    } catch (error) {
      console.error("Unable to load models:", error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="filter-bar">

      <div className="filter-group">
        <label>Date Range</label>

        <select
          value={days}
          onChange={(e) =>
            setDays(Number(e.target.value))
          }
        >
          <option value={7}>Last 7 Days</option>
          <option value={30}>Last 30 Days</option>
          <option value={90}>Last 90 Days</option>
        </select>
      </div>

      <div className="filter-group">
        <label>Model</label>

        <select
          value={modelId}
          onChange={(e) =>
            setModelId(e.target.value)
          }
        >
          <option value="">
            All Models
          </option>

          {!loading &&
            models.map((model) => (
              <option
                key={model.id}
                value={model.id}
              >
                {model.name}
              </option>
            ))}
        </select>
      </div>

    </div>
  );
}

export default FilterBar;