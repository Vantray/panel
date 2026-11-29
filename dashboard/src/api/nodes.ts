import { fetch } from "@/api/client";
import type { FilterUsageType } from "@/api/system";
import { useQuery } from "@tanstack/react-query";
import { z } from "zod";

export const NodeSchema = z.object({
  name: z.string().min(1),
  address: z.string().min(1),
  port: z
    .number()
    .min(1)
    .or(z.string().transform((v) => parseFloat(v))),
  api_port: z
    .number()
    .min(1)
    .or(z.string().transform((v) => parseFloat(v))),
  xray_version: z.string().nullable().optional(),
  id: z.number().nullable().optional(),
  status: z.enum(["connected", "connecting", "error", "disabled"]).nullable().optional(),
  message: z.string().nullable().optional(),
  add_as_new_host: z.boolean().optional(),
  usage_coefficient: z.number().or(z.string().transform((v) => parseFloat(v))),
});

export const getNodeDefaultValues = (): NodeType => ({
  name: "",
  address: "",
  port: 62050,
  api_port: 62051,
  xray_version: "",
  usage_coefficient: 1,
});

export const nodeStatusSchema = z.enum(["connected", "connecting", "error", "disabled"]);
export type NodeStatus = z.infer<typeof nodeStatusSchema>;

export const nodeResponseSchema = z.object({
  name: z.string(),
  address: z.string(),
  port: z.union([z.number(), z.string()]),
  api_port: z.union([z.number(), z.string()]),
  xray_version: z.string().nullable().optional(),
  id: z.number().nullable().optional(),
  status: nodeStatusSchema.nullable().optional(),
  message: z.string().nullable().optional(),
  add_as_new_host: z.boolean().optional(),
  usage_coefficient: z.union([z.number(), z.string()]),
});
export type NodeType = z.infer<typeof nodeResponseSchema>;

export const nodeSettingsSchema = z.object({
  min_node_version: z.string(),
  certificate: z.string(),
});
export type NodeSettings = z.infer<typeof nodeSettingsSchema>;

export const nodesUsageSchema = z.object({
  usages: z.array(z.object({ node_name: z.string(), uplink: z.number(), downlink: z.number() })),
});
export type NodesUsageResponse = z.infer<typeof nodesUsageSchema>;

export const NODES_QUERY_KEY = ["nodes"];
const NODE_SETTINGS_QUERY_KEY = ["node-settings"];

export const getNodes = () => fetch<NodeType[]>("/nodes");
export const addNode = (body: NodeType) => fetch("/node", { method: "POST", body });
export const updateNode = (body: NodeType) =>
  fetch(`/node/${body.id}`, {
    method: "PUT",
    body,
  });
export const deleteNode = (node: NodeType) =>
  fetch(`/node/${node.id}`, {
    method: "DELETE",
  });
export const reconnectNode = (node: NodeType) =>
  fetch(`/node/${node.id}/reconnect`, {
    method: "POST",
  });
export const getNodesUsage = (query: FilterUsageType) =>
  fetch<NodesUsageResponse>("/nodes/usage", { query });

export const useNodesQuery = (refetchInterval?: number) => {
  return useQuery<NodeType[], Error>({
    queryKey: NODES_QUERY_KEY,
    queryFn: getNodes,
    refetchInterval,
    refetchOnWindowFocus: false,
  });
};

export const useNodeSettings = () => {
  return useQuery<NodeSettings, Error>({
    queryKey: NODE_SETTINGS_QUERY_KEY,
    queryFn: () => fetch<NodeSettings>("/node/settings"),
  });
};
