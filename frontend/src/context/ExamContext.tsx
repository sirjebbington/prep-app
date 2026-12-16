import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api } from '../api/client';
import type { ExamDetailOut } from '../api/types';
import { useAuth } from '../auth/AuthContext';
import { kvGet, kvSet } from '../offline/db';

interface ExamContextValue {
  exam: ExamDetailOut | null;
  loading: boolean;
  error: string | null;
  refreshExam: () => Promise<void>;
}

const ExamContext = createContext<ExamContextValue | null>(null);

export function ExamProvider({ children }: { children: React.ReactNode }) {
  const { role } = useAuth();
  const [exam, setExam] = useState<ExamDetailOut | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshExam = useCallback(async () => {
    if (!role) {
      setExam(null);
      return;
    }
    setLoading(true);
    setError(null);
    try {
      const data = await api<ExamDetailOut>('/exams/active');
      setExam(data);
      void kvSet('activeExam', data);
    } catch (err) {
      const cached = await kvGet<ExamDetailOut>('activeExam');
      if (cached) {
        setExam(cached);
      } else {
        setError(err instanceof Error ? err.message : 'Failed to load active exam');
      }
    } finally {
      setLoading(false);
    }
  }, [role]);

  useEffect(() => {
    if (role) {
      void refreshExam();
    } else {
      setExam(null);
    }
  }, [role, refreshExam]);

  return (
    <ExamContext.Provider value={{ exam, loading, error, refreshExam }}>
      {children}
    </ExamContext.Provider>
  );
}

export function useActiveExam(): ExamContextValue {
  const ctx = useContext(ExamContext);
  if (!ctx) {
    throw new Error('useActiveExam must be used inside ExamProvider');
  }
  return ctx;
}
