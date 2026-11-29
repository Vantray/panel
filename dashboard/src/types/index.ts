// Thin type shim: the only module below pages allowed to import from @/api.
// Contains ONLY `export type` re-export statements — no logic.
// -- users --
export type {
  DataLimitResetStrategy,
  FilterType,
  ProxyKeys,
  ProxyType,
  Status,
  User,
  UserCreate,
  UserInbounds,
  UserStatus,
  UserUsageResponse,
} from "@/api/users";
// -- nodes --
export type { NodeSettings, NodeStatus, NodeType, NodesUsageResponse } from "@/api/nodes";
// -- hosts --
export type { HostsSchema, ProxyHost, ProxyHostSecurity } from "@/api/hosts";
// -- system --
export type {
  FilterUsageType,
  InboundType,
  Inbounds,
  InboundsResponse,
  ProtocolType,
  SystemInfo,
} from "@/api/system";
// -- core --
export type { CoreInfo } from "@/api/core";
// -- auth --
export type { Admin } from "@/api/auth";
