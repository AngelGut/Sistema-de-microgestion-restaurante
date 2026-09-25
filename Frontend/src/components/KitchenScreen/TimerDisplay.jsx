import { useEffect, useState } from 'react';
import { minutosDesde } from '../../utils/formatters';
import { Icon } from '../Common/Icon';

const UMBRAL_URGENTE_MIN = 15;

export function TimerDisplay({ createdAt }) {
  const [minutos, setMinutos] = useState(() => minutosDesde(createdAt));

  useEffect(() => {
    const interval = setInterval(() => setMinutos(minutosDesde(createdAt)), 15000);
    return () => clearInterval(interval);
  }, [createdAt]);

  const urgente = minutos >= UMBRAL_URGENTE_MIN;

  return (
    <span
      className={`font-inter text-label-md 2xl:text-body-md font-bold px-2 2xl:px-3 py-0.5 2xl:py-1 rounded flex items-center gap-1 ${
        urgente ? 'bg-error text-on-error animate-pulse' : 'text-secondary-fixed'
      }`}
    >
      <Icon name={urgente ? 'warning' : 'schedule'} className="text-[16px]" />
      {minutos}m
    </span>
  );
}

export default TimerDisplay;
