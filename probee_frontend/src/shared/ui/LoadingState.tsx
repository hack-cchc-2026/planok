interface LoadingStateProps {
  message?: string;
}

export function LoadingState({ message = "Cargando..." }: LoadingStateProps) {
  return (
    <p role="status" className="p-6 text-base text-gray-700">
      {message}
    </p>
  );
}
