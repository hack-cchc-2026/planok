import { cva, type VariantProps } from "class-variance-authority";
import { forwardRef, type ButtonHTMLAttributes } from "react";

import { cn } from "../lib/utils";

const buttonVariants = cva(
  "relative inline-flex items-center justify-center gap-2 rounded-xl font-semibold transition-[background-color,border-color,box-shadow,transform] duration-150 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent disabled:cursor-not-allowed disabled:opacity-60 active:translate-y-px",
  {
    variants: {
      variant: {
        primary:
          "bg-brand-600 text-white shadow-button-brand hover:bg-brand-700 active:bg-brand-700",
        secondary:
          "border border-line/15 bg-surface text-content-strong shadow-button hover:border-line/25 hover:bg-hover/[0.04]",
        ghost: "text-content hover:bg-hover/[0.06] hover:text-content-strong",
        dark: "border border-white/10 bg-white/[0.06] text-frost-100 hover:border-white/20 hover:bg-white/10",
      },
      size: {
        md: "min-h-12 px-5 text-base md:min-h-11 md:text-sm",
        sm: "min-h-11 px-4 text-sm md:min-h-9",
        icon: "h-12 w-12 md:h-10 md:w-10",
      },
    },
    defaultVariants: { variant: "primary", size: "md" },
  },
);

interface ButtonProps
  extends ButtonHTMLAttributes<HTMLButtonElement>,
  VariantProps<typeof buttonVariants> {}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, type = "button", ...buttonProps }, ref) => (
    <button
      ref={ref}
      type={type}
      className={cn(buttonVariants({ variant, size }), className)}
      {...buttonProps}
    />
  ),
);

Button.displayName = "Button";
