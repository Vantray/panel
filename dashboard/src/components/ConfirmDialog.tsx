import { Button, Modal } from "@heroui/react";
import { ArrowPathIcon, TrashIcon } from "@heroicons/react/24/outline";
import { useTranslation } from "react-i18next";
import { useState, type FC } from "react";
import { Dialog } from "@/components/Dialog";
import { useConfirmStore } from "@/hooks/useConfirm";
import type { ConfirmRequest } from "@/hooks/useConfirm";
import { generateErrorMessage } from "@/lib/toast";
import { IconBlock } from "@/ui/IconBlock";

const defaultIcon = (tone: "danger" | "accent") =>
  tone === "accent" ? <ArrowPathIcon className="size-5" /> : <TrashIcon className="size-5" />;

/** Mount once next to the page that triggers confirmations: renders the
 * queued confirmation dialogs, one at a time. */
export const ConfirmDialogHost: FC = () => {
  const queue = useConfirmStore((state) => state.queue);
  const [pending, setPending] = useState(false);
  const { t } = useTranslation();
  const current = queue[0];

  const finish = (request: ConfirmRequest, result: boolean) => {
    // Drop the request only if it is still the current one — a cancel during
    // a pending action abandons that action's resolution instead.
    useConfirmStore.setState((state) =>
      state.queue[0] === request ? { queue: state.queue.slice(1) } : state,
    );
    request.resolve(result);
  };

  if (!current) return null;

  const onConfirm = () => {
    const request = current;
    if (!request.action) {
      finish(request, true);
      return;
    }
    setPending(true);
    request
      .action()
      .then(() => finish(request, true))
      .catch((err: unknown) => {
        // The host owns error surfacing; the dialog stays open for a retry.
        generateErrorMessage(err);
      })
      .finally(() => setPending(false));
  };

  return (
    <Dialog
      isOpen
      onClose={() => finish(current, false)}
      size="sm"
      dialogClassName="sm:max-w-sm"
      header={
        <IconBlock tone={current.tone ?? "danger"}>
          {current.icon ?? defaultIcon(current.tone ?? "danger")}
        </IconBlock>
      }
    >
      <Modal.Body>
        <p className="text-lg font-semibold">{current.title}</p>
        <p className="mt-1 text-sm text-muted">{current.message}</p>
      </Modal.Body>
      <Modal.Footer>
        <Button size="sm" variant="outline" fullWidth onPress={() => finish(current, false)}>
          {current.cancelLabel ?? t("cancel")}
        </Button>
        <Button
          size="sm"
          fullWidth
          variant={(current.tone ?? "danger") === "danger" ? "danger" : "primary"}
          isPending={pending}
          onPress={() => void onConfirm()}
        >
          {current.confirmLabel}
        </Button>
      </Modal.Footer>
    </Dialog>
  );
};
