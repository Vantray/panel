import type { FilterType, User } from "@/types";
import { getUsersPerPageLimitSize } from "@/lib/userPreference";
import { create } from "zustand";

type UIState = {
  isCreatingNewUser: boolean;
  editingUser: User | null | undefined;
  filters: FilterType;
  subscribeUrl: string | null;
  QRcodeLinks: string[] | null;
  isEditingHosts: boolean;
  isEditingNodes: boolean;
  isShowingNodesUsage: boolean;
  isEditingCore: boolean;
  onCreateUser: (isOpen: boolean) => void;
  onEditingUser: (user: User | null) => void;
  onFilterChange: (filters: Partial<FilterType>) => void;
  setQRCode: (links: string[] | null) => void;
  setSubLink: (subscribeURL: string | null) => void;
  onEditingHosts: (isEditingHosts: boolean) => void;
  onEditingNodes: (isEditingNodes: boolean) => void;
  onShowingNodesUsage: (isShowingNodesUsage: boolean) => void;
};

export const useDashboard = create<UIState>()((set) => ({
  isCreatingNewUser: false,
  editingUser: null,
  QRcodeLinks: null,
  subscribeUrl: null,
  filters: {
    search: "",
    limit: getUsersPerPageLimitSize(),
    sort: "-created_at",
  },
  isEditingHosts: false,
  isEditingNodes: false,
  isShowingNodesUsage: false,
  isEditingCore: false,
  onCreateUser: (isCreatingNewUser) => set({ isCreatingNewUser }),
  onEditingUser: (editingUser) => set({ editingUser }),
  onFilterChange: (filters) => set((state) => ({ filters: { ...state.filters, ...filters } })),
  setQRCode: (QRcodeLinks) => set({ QRcodeLinks }),
  setSubLink: (subscribeUrl) => set({ subscribeUrl }),
  onEditingHosts: (isEditingHosts) => set({ isEditingHosts }),
  onEditingNodes: (isEditingNodes) => set({ isEditingNodes }),
  onShowingNodesUsage: (isShowingNodesUsage) => set({ isShowingNodesUsage }),
}));
