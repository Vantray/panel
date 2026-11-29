import { Modal } from "@heroui/react";
import { IconBlock } from "@/ui/IconBlock";
import type { FC, ReactNode } from "react";

export type DialogProps = {
  isOpen: boolean;
  onClose: () => void;
  header?: ReactNode;
  icon?: ReactNode;
  title?: ReactNode;
  size?: "sm" | "lg";
  containerClassName?: string;
  dialogClassName?: string;
  backdropVariant?: "opaque" | "blur";
  children: ReactNode;
};

export const Dialog: FC<DialogProps> = ({
  isOpen,
  onClose,
  header,
  icon,
  title,
  size = "lg",
  containerClassName,
  dialogClassName,
  backdropVariant,
  children,
}) => {
  const showHeader = header !== undefined || icon !== undefined || title !== undefined;
  return (
    <Modal
      isOpen={isOpen}
      onOpenChange={(open) => {
        if (!open) onClose();
      }}
    >
      <Modal.Backdrop variant={backdropVariant}>
        <Modal.Container size={size} className={containerClassName}>
          <Modal.Dialog className={dialogClassName}>
            <Modal.CloseTrigger />
            {showHeader && (
              <Modal.Header>
                {header !== undefined ? (
                  header
                ) : icon !== undefined && title !== undefined ? (
                  <div className="flex items-center gap-2">
                    <IconBlock>{icon}</IconBlock>
                    <p className="text-lg font-semibold">{title}</p>
                  </div>
                ) : (
                  <IconBlock>{icon}</IconBlock>
                )}
              </Modal.Header>
            )}
            {children}
          </Modal.Dialog>
        </Modal.Container>
      </Modal.Backdrop>
    </Modal>
  );
};
