interface EmptyStateProps {
  message: string;
}

export function EmptyState({ message }: EmptyStateProps) {
  return <p className="p-6 text-base text-gray-700">{message}</p>;
}
