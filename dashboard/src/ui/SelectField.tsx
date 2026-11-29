import {
  Label,
  ListBox,
  Select,
  SelectIndicator,
  SelectPopover,
  SelectTrigger,
  SelectValue,
} from "@heroui/react";

export type SelectFieldOption = {
  value: string;
  label: string;
  textValue?: string;
};

export type SelectFieldProps = {
  label?: string;
  ariaLabel?: string;
  value: string;
  onChange: (value: string) => void;
  options: SelectFieldOption[];
  isDisabled?: boolean;
  placeholder?: string;
  className?: string;
};

export const SelectField = ({
  label,
  ariaLabel,
  value,
  onChange,
  options,
  isDisabled,
  placeholder,
  className,
}: SelectFieldProps) => {
  return (
    <Select
      fullWidth
      className={className}
      aria-label={label ?? ariaLabel}
      isDisabled={isDisabled}
      placeholder={placeholder}
      value={value}
      onChange={(next) => onChange(String(next))}
    >
      {label && <Label>{label}</Label>}
      <SelectTrigger>
        <SelectValue />
        <SelectIndicator />
      </SelectTrigger>
      <SelectPopover>
        <ListBox>
          {options.map((option) => (
            <ListBox.Item
              key={option.value}
              id={option.value}
              textValue={option.textValue ?? option.label}
            >
              {option.label}
              <ListBox.ItemIndicator />
            </ListBox.Item>
          ))}
        </ListBox>
      </SelectPopover>
    </Select>
  );
};
