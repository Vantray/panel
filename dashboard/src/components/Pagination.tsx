import { Button, Label } from "@heroui/react";
import { ArrowLongLeftIcon, ArrowLongRightIcon } from "@heroicons/react/24/outline";
import { SelectField } from "@/ui/SelectField";
import type { FC } from "react";
import { useTranslation } from "react-i18next";
import { cn } from "@/lib/utils";

const MINIMAL_PAGE_ITEM_COUNT = 5;

/**
 * Generate numeric page items around current page.
 *   - Always include first and last page
 *   - Add ellipsis if needed
 */
function generatePageItems(total: number, current: number, width: number) {
  if (width < MINIMAL_PAGE_ITEM_COUNT) {
    throw new Error(`Must allow at least ${MINIMAL_PAGE_ITEM_COUNT} page items`);
  }
  if (width % 2 === 0) {
    throw new Error(`Must allow odd number of page items`);
  }
  if (total < width) {
    return [...new Array(total).keys()];
  }
  const left = Math.max(0, Math.min(total - width, current - Math.floor(width / 2)));
  const items: (string | number)[] = new Array(width);
  for (let i = 0; i < width; i += 1) {
    items[i] = i + left;
  }
  // replace non-ending items with placeholders
  if (Number(items[0]) > 0) {
    items[0] = 0;
    items[1] = "prev-more";
  }
  if (Number(items[items.length - 1]) < total - 1) {
    items[items.length - 1] = total - 1;
    items[items.length - 2] = "next-more";
  }
  return items;
}

export type PaginationProps = {
  page: number;
  pageCount: number;
  onPageChange: (page: number) => void;
  perPage?: number;
  perPageOptions?: number[];
  onPerPageChange?: (perPage: number) => void;
};

export const Pagination: FC<PaginationProps> = ({
  page,
  pageCount,
  onPageChange,
  perPage,
  perPageOptions,
  onPerPageChange,
}) => {
  const { t } = useTranslation();
  const pages = generatePageItems(pageCount, page, 7);

  return (
    <div className="mt-4 flex flex-col justify-between gap-4 md:flex-row">
      {perPage !== undefined && perPageOptions !== undefined && onPerPageChange !== undefined && (
        <div className="order-2 flex items-center gap-2 md:order-1">
          <SelectField
            className="min-w-18"
            ariaLabel="page size"
            value={String(perPage)}
            onChange={(value) => onPerPageChange(parseInt(value))}
            options={perPageOptions.map((size) => ({ value: String(size), label: String(size) }))}
          />
          <Label className="whitespace-nowrap text-sm font-normal">{t("itemsPerPage")}</Label>
        </div>
      )}

      <div className="order-1 flex flex-wrap items-center gap-1 md:order-2">
        <Button
          size="sm"
          variant="outline"
          onPress={() => onPageChange(page - 1)}
          isDisabled={page === 0 || pageCount === 0}
        >
          <ArrowLongLeftIcon className="size-4" />
          {t("previous")}
        </Button>
        {pages.map((pageIndex) => {
          if (typeof pageIndex === "string")
            return (
              <Button key={pageIndex} size="sm" variant="ghost" isDisabled>
                ...
              </Button>
            );
          return (
            <Button
              key={pageIndex}
              size="sm"
              variant={pageIndex === page ? "primary" : "outline"}
              className={cn(pageIndex === page && "font-semibold")}
              onPress={() => onPageChange(pageIndex)}
            >
              {pageIndex + 1}
            </Button>
          );
        })}
        <Button
          size="sm"
          variant="outline"
          onPress={() => onPageChange(page + 1)}
          isDisabled={page + 1 === pageCount || pageCount === 0}
        >
          {t("next")}
          <ArrowLongRightIcon className="size-4" />
        </Button>
      </div>
    </div>
  );
};
