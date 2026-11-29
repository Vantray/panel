import { FieldError, Label } from "@heroui/react";
import type { ReactNode } from "react";

export type FormFieldProps = {
  label: string;
  error?: string;
  fieldId?: string;
  info?: ReactNode;
  children: (props: { id: string }) => ReactNode;
};

export const FormField = ({ label, error, fieldId, info, children }: FormFieldProps) => (
  <div className="flex flex-col gap-1">
    <div className="flex items-center justify-between gap-1">
      <Label htmlFor={fieldId}>{label}</Label>
      {info}
    </div>
    {children({ id: fieldId ?? "" })}
    {error && <FieldError>{error}</FieldError>}
  </div>
);
