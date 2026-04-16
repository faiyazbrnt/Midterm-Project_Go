import { useEffect, useRef, useState } from 'react';
import { api } from '../services/api';

const DEFAULT_REFRESH_INTERVAL_MS = Number(import.meta.env.VITE_REALTIME_REFRESH_INTERVAL_MS || 8000);
const DEFAULT_TRANSPORT = import.meta.env.VITE_REALTIME_TRANSPORT || 'polling';

function normalizePayload(payload) {
  return {
    bitcoin: { usd: payload?.bitcoin?.usd ?? null },
    ethereum: { usd: payload?.ethereum?.usd ?? null },
    timestamp: payload?.timestamp || '',
    message: payload?.message || '',
  };
}

function buildSocketUrl() {
  const baseUrl = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
  const socketBase = baseUrl.replace(/^http/i, 'ws');
  return `${socketBase}/ws/crypto`;
}

export function useRealtimeCrypto(options = {}) {
  const transport = options.transport || DEFAULT_TRANSPORT;
  const refreshIntervalMs = options.refreshIntervalMs || DEFAULT_REFRESH_INTERVAL_MS;

  const [data, setData] = useState(null);
  const [previousData, setPreviousData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState('');
  const [lastUpdated, setLastUpdated] = useState('');
  const [connectionState, setConnectionState] = useState('idle');

  const currentDataRef = useRef(null);

  useEffect(() => {
    let active = true;
    let intervalId;
    let socket;

    async function applyPayload(payload) {
      const normalized = normalizePayload(payload);

      if (!active) {
        return;
      }

      setPreviousData(currentDataRef.current);
      currentDataRef.current = normalized;
      setData(normalized);
      setLastUpdated(normalized.timestamp);
      setError('');
      setIsLoading(false);
    }

    async function fetchRealtime() {
      try {
        const payload = await api.getRealtimeCrypto();
        await applyPayload(payload);
      } catch (requestError) {
        if (!active) {
          return;
        }

        setError(requestError.message || 'Unable to load live crypto data.');
        setIsLoading(false);
      }
    }

    if (transport === 'websocket') {
      setConnectionState('connecting');
      socket = new WebSocket(buildSocketUrl());

      socket.onopen = () => {
        if (active) {
          setConnectionState('connected');
          setIsLoading(false);
        }
      };

      socket.onmessage = (event) => {
        try {
          const payload = JSON.parse(event.data);
          void applyPayload(payload);
        } catch {
          if (active) {
            setError('Received malformed live data from the websocket feed.');
            setIsLoading(false);
          }
        }
      };

      socket.onerror = () => {
        if (active) {
          setConnectionState('error');
          setError('Live websocket connection failed. Falling back to polling is recommended.');
          setIsLoading(false);
        }
      };

      socket.onclose = () => {
        if (active) {
          setConnectionState('closed');
        }
      };
    } else {
      setConnectionState('polling');
      void fetchRealtime();
      intervalId = window.setInterval(() => {
        void fetchRealtime();
      }, refreshIntervalMs);
    }

    return () => {
      active = false;

      if (intervalId) {
        window.clearInterval(intervalId);
      }

      if (socket && socket.readyState !== WebSocket.CLOSED) {
        socket.close(1000, 'Component unmounted');
      }
    };
  }, [refreshIntervalMs, transport]);

  return {
    data,
    previousData,
    isLoading,
    error,
    lastUpdated,
    connectionState,
  };
}
