import { Button, Modal } from "@heroui/react";
import { FormProvider } from "react-hook-form";
import type { FieldValues, UseFormReturn } from "react-hook-form";
import type { ReactNode } from "react";
import { Dialog } from "@/components/Dialog";

export type FormDialogProps<T extends FieldValues> = {
  isOpen: boolean;
  onClose: () => void;
  form: UseFormReturn<T>;
  onSubmit: (values: T) => void | Promise<void>;
  header?: ReactNode;
  error?: ReactNode | null;
  footer?: ReactNode;
  submitLabel?: string;
  isPending?: boolean;
  size?: "sm" | "lg";
  backdropVariant?: "opaque" | "blur";
  containerClassName?: string;
  dialogClassName?: string;
  children: ReactNode;
};

export const FormDialog = <T extends FieldValues>({
  isOpen,
  onClose,
  form,
  onSubmit,
  header,
  error,
  footer,
  submitLabel,
  isPending,
  size,
  backdropVariant,
  containerClassName,
  dialogClassName,
  children,
}: FormDialogProps<T>) => {
  return (
    <Dialog
      isOpen={isOpen}
      onClose={onClose}
      header={header}
      size={size}
      backdropVariant={backdropVariant}
      containerClassName={containerClassName}
      dialogClassName={dialogClassName}
    >
      <FormProvider {...form}>
        <form onSubmit={form.handleSubmit(onSubmit)}>
          {children}
          {error != null && error}
          {footer !== undefined ? (
            footer
          ) : submitLabel !== undefined ? (
            <Modal.Footer className="shrink-0 justify-end">
              <Button className="px-5" type="submit" size="sm" isPending={isPending}>
                {submitLabel}
              </Button>
            </Modal.Footer>
          ) : null}
        </form>
      </FormProvider>
    </Dialog>
  );
};
