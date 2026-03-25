interface LoadingSpinnerProps {
  size?: 'sm' | 'md' | 'lg';
  message?: string;
}

export function LoadingSpinner({ size = 'md', message }: LoadingSpinnerProps) {
  const sizeClass = size === 'sm' ? 'spinner-sm' : size === 'lg' ? 'spinner-lg' : '';

  return (
    <div className="loading-page">
      <div className={`spinner ${sizeClass}`}>
        <div className="spinner-ring" />
      </div>
      {message && <p className="text-muted text-sm">{message}</p>}
    </div>
  );
}
