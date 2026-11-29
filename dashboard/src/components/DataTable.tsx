import { Table } from "@heroui/react";
import type { SortDescriptor } from "@heroui/react";
import { ChevronDownIcon, ChevronUpIcon } from "@heroicons/react/24/outline";
import {
  flexRender,
  rowSortingFeature,
  tableFeatures,
  useTable,
  type createColumnHelper,
  type RowData,
} from "@tanstack/react-table";
import { cn } from "@/lib/utils";
import type { ReactNode } from "react";

const dataTableFeatures = tableFeatures({ rowSortingFeature });

export type DataTableFeatures = typeof dataTableFeatures;

export type DataTableColumnDefs<T extends RowData> = ReturnType<
  ReturnType<typeof createColumnHelper<DataTableFeatures, T>>["columns"]
>;

export type DataTableProps<T extends RowData> = {
  data: T[];
  columns: DataTableColumnDefs<T>;
  getRowId?: (row: T) => string;
  sortDescriptor?: SortDescriptor | null;
  onSortChange?: (descriptor: SortDescriptor) => void;
  onRowAction?: (key: string) => void;
  renderEmptyState?: () => ReactNode;
  cellClassName?: Record<string, string>;
  headerCellClassName?: Record<string, string>;
  rowHeaderId?: string;
  ariaLabel?: string;
  minWidthClass?: string;
};

export const DataTable = <T extends RowData>({
  data,
  columns,
  getRowId,
  sortDescriptor,
  onSortChange,
  onRowAction,
  renderEmptyState,
  cellClassName,
  headerCellClassName,
  rowHeaderId,
  ariaLabel,
  minWidthClass,
}: DataTableProps<T>) => {
  const table = useTable({ columns, data, features: dataTableFeatures, getRowId });

  return (
    <Table variant="primary">
      <Table.ScrollContainer>
        <Table.Content
          aria-label={ariaLabel}
          className={minWidthClass}
          sortDescriptor={sortDescriptor ?? undefined}
          onSortChange={onSortChange ? (descriptor) => onSortChange(descriptor) : undefined}
          onRowAction={onRowAction ? (key) => onRowAction(String(key)) : undefined}
        >
          <Table.Header>
            {table.getHeaderGroups()[0]?.headers.map((header) => {
              const canSort = header.column.getCanSort();
              const label = flexRender(header.column.columnDef.header, header.getContext());
              return (
                // `id` is required for React Aria sorting — React strips
                // `key` from props, so the column id must be passed explicitly.
                <Table.Column
                  key={header.id}
                  id={header.id}
                  allowsSorting={canSort}
                  isRowHeader={rowHeaderId !== undefined && header.id === rowHeaderId}
                  className={cn("uppercase", headerCellClassName?.[header.id])}
                >
                  {canSort
                    ? ({ sortDirection }) => (
                        <Table.SortableColumnHeader
                          showIndicator={false}
                          className="flex w-fit items-center gap-2"
                        >
                          {sortDirection === "ascending" ? (
                            <ChevronUpIcon className="size-3 shrink-0" />
                          ) : sortDirection === "descending" ? (
                            <ChevronDownIcon className="size-3 shrink-0" />
                          ) : null}
                          {label}
                        </Table.SortableColumnHeader>
                      )
                    : label}
                </Table.Column>
              );
            })}
          </Table.Header>
          <Table.Body renderEmptyState={renderEmptyState}>
            {table.getRowModel().rows.map((row) => (
              <Table.Row key={row.id} id={row.id}>
                {row.getAllCells().map((cell) => (
                  <Table.Cell key={cell.id} className={cellClassName?.[cell.column.id]}>
                    {flexRender(cell.column.columnDef.cell, cell.getContext())}
                  </Table.Cell>
                ))}
              </Table.Row>
            ))}
          </Table.Body>
        </Table.Content>
      </Table.ScrollContainer>
    </Table>
  );
};
