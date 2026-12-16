import { useEffect, useState } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { ApiError } from '../api/client';
import { useAuth } from '../auth/AuthContext';
import { PinPad } from '../components/PinPad';
import { ThemeToggle } from '../components/ThemeToggle';

interface LocationState {
  from?: {
    pathname: string;
    search?: string;
    hash?: string;
  };
}

export function LoginPage() {
  const { role, login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const state = location.state as LocationState | null;

  const [pin, setPin] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [shakeKey, setShakeKey] = useState(0);

  useEffect(() => {
    if (role) {
      const target = state?.from
        ? `${state.from.pathname}${state.from.search ?? ''}${state.from.hash ?? ''}`
        : '/';
      navigate(target, { replace: true });
    }
  }, [role, navigate, state]);

  const handleSubmit = async () => {
    const trimmed = pin.trim();
    if (trimmed.length < 4 || submitting) return;

    setSubmitting(true);
    setError(null);
    try {
      await login(trimmed);
      const target = state?.from
        ? `${state.from.pathname}${state.from.search ?? ''}${state.from.hash ?? ''}`
        : '/';
      navigate(target, { replace: true });
    } catch (err) {
      setPin('');
      setShakeKey((k) => k + 1);
      if (err instanceof ApiError) {
        if (err.status === 429) {
          setError(err.detail || 'Too many failed PIN attempts. Please wait 15 minutes.');
        } else if (err.status === 401) {
          setError('Incorrect PIN. Please try again.');
        } else {
          setError(err.detail);
        }
      } else {
        setError('Unable to reach server. Check your connection and try again.');
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4 bg-cream-100 dark:bg-stone-950 relative">
      <div className="absolute top-4 right-4">
        <ThemeToggle />
      </div>

      <div className="w-full max-w-md rounded-3xl bg-white dark:bg-stone-900 border border-stone-200/90 dark:border-stone-800 shadow-xl p-6 sm:p-8 space-y-6">
        <div className="text-center space-y-2">
          <div className="mx-auto w-14 h-14 rounded-2xl bg-teal-700/10 dark:bg-teal-900/40 flex items-center justify-center">
            <img src="/favicon.svg" alt="ExamPrep" className="w-11 h-11 rounded-xl" />
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            Exam Prep — OPSC ASO
          </h1>
          <p className="text-sm text-stone-500 dark:text-stone-400">
            Enter your 4–8 digit learner or admin PIN to continue
          </p>
        </div>

        {error && (
          <div
            role="alert"
            className="rounded-xl px-4 py-3 text-sm font-medium bg-rose-50 dark:bg-rose-950/50 border border-rose-200 dark:border-rose-800 text-rose-800 dark:text-rose-200 text-center"
          >
            {error}
          </div>
        )}

        <PinPad
          value={pin}
          onChange={(next) => {
            setPin(next);
            if (error) setError(null);
          }}
          onSubmit={() => {
            void handleSubmit();
          }}
          disabled={submitting}
          error={error}
          shakeKey={shakeKey}
          minLength={4}
          maxLength={8}
        />

        <p className="text-center text-xs text-stone-400 dark:text-stone-500">
          Tip: You can also type digits directly on a keyboard and press Enter.
        </p>
      </div>
    </div>
  );
}
