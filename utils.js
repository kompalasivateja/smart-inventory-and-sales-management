import { useCallback, useEffect, useState } from 'react';
import api, { errorText } from './api';

export const money = (value) =>
  `₹${Number(value || 0).toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;

export const dateTime = (value) => new Date(value).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' });

export function useFetch(url, initial) {
  const [data, setData] = useState(initial);
  const [error, setError] = useState('');
  const reload = useCallback(
    () => api.get(url).then((r) => { setData(r.data); setError(''); }).catch((e) => setError(errorText(e))),
    [url],
  );
  useEffect(() => { reload(); }, [reload]);
  return { data, error, reload };
}
