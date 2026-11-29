import type { ReactNode } from "react";
import { create } from "zustand";

export type ConfirmOptions = {
  title: string;
  message?: ReactNode;
  tone?: "danger" | "accent";
  icon?: ReactNode;
  confirmLabel: string;
  cancelLabel?: string;
  action?: () => Promise<unknown>;
};

export type ConfirmRequest = ConfirmOptions & {
  resolve: (confirmed: boolean) => void;
};

type ConfirmStore = {
  queue: ConfirmRequest[];
  push: (request: ConfirmRequest) => void;
};

export const useConfirmStore = create<ConfirmStore>()((set) => ({
  queue: [],
  push: (request) => set((state) => ({ queue: [...state.queue, request] })),
}));

export const useConfirm = () => {
  const push = useConfirmStore((state) => state.push);
  return (options: ConfirmOptions): Promise<boolean> =>
    new Promise((resolve) => {
      push({ ...options, resolve });
    });
};
