import { Alert, AlertContent, AlertDescription } from "@heroui/react";

export const ErrorAlert = ({ message }: { message: string | null | undefined }) => {
  if (!message) return null;
  return (
    <Alert status="danger" className="rounded-lg">
      <AlertContent>
        <AlertDescription>{message}</AlertDescription>
      </AlertContent>
    </Alert>
  );
};
