import {
  useState,
  useRef,
  useEffect,
  type ReactNode,
  type ComponentProps,
} from "react";
import { Slot } from "@radix-ui/react-slot";
import { cva, type VariantProps } from "class-variance-authority";
import { twMerge } from "tailwind-merge";
import {
  Check,
  ChevronDown,
  CircleAlert,
  X,
  LoaderCircle,
  type LucideIcon,
} from "lucide-react";
import { motion } from "motion/react";

// Local shadcn/ui button variant. All controls use a shared focus and size scale.
const variants = cva(
  "btn inline-flex items-center justify-center gap-2 shrink-0 font-medium rounded-lg transition-colors disabled:cursor-not-allowed disabled:opacity-55",
  {
    variants: {
      variant: {
        primary: "solid",
        outline: "outline-btn",
        ghost: "ghost",
        quiet: "quiet",
      },
      size: { md: "h-10 px-4", sm: "h-8 px-2.5", icon: "size-9 p-0" },
    },
    defaultVariants: { variant: "primary", size: "md" },
  },
);
export function Button({
  asChild = false,
  variant,
  size,
  className,
  ...props
}: ComponentProps<"button"> &
  VariantProps<typeof variants> & { asChild?: boolean }) {
  const Comp = asChild ? Slot : "button";
  return (
    <Comp
      className={twMerge(variants({ variant, size }), className)}
      {...props}
    />
  );
}
export function IconBtn({
  label,
  children,
  ...props
}: ComponentProps<"button"> & { label: string }) {
  return (
    <Button
      variant="ghost"
      size="icon"
      title={label}
      aria-label={label}
      {...props}
    >
      {children}
    </Button>
  );
}
export function Notice({ text, retry }: { text: string; retry?: () => void }) {
  return (
    <div className="notice" role="alert">
      <CircleAlert />
      <div className="flex-1">{text}</div>
      {retry && <button onClick={retry}>Yeniden dene</button>}
    </div>
  );
}
export function Empty({
  icon: Icon,
  title,
  body,
  children,
}: {
  icon: LucideIcon;
  title: string;
  body: string;
  children?: ReactNode;
}) {
  return (
    <div className="empty">
      <Icon size={30} />
      <h3>{title}</h3>
      <p>{body}</p>
      {children}
    </div>
  );
}
export function Busy({ children }: { children: ReactNode }) {
  return (
    <div className="busy" role="status">
      <div className="flex items-center gap-2.5">
        <LoaderCircle className="spin" />
        {children}
      </div>
      <div className="tracks">
        <i />
        <i />
        <i />
      </div>
    </div>
  );
}
export function Toggle({
  checked,
  title,
  desc,
  onChange,
}: {
  checked: boolean;
  title: string;
  desc: string;
  onChange: (b: boolean) => void;
}) {
  return (
    <button
      className="switch-row"
      role="switch"
      aria-label={title}
      aria-checked={checked}
      onClick={() => onChange(!checked)}
    >
      <span>
        <strong>{title}</strong>
        <small>{desc}</small>
      </span>
      <span className="switch">
        <i />
      </span>
    </button>
  );
}
type Choices = { value: string; label: string; desc?: string }[];
export function SelectMenu({
  options,
  value,
  choose,
  icon: Icon,
  label,
  short,
}: {
  options: Choices;
  value: string;
  choose: (s: string) => void;
  icon: LucideIcon;
  label: string;
  short?: string;
}) {
  const [open, set] = useState(false);
  const container = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);
  const [up, setUp] = useState(false);
  function close() {
    set(false);
    button.current?.focus();
  }
  useEffect(() => {
    if (!open) return;
    function outside(e: Event) {
      if (!e.composedPath().includes(container.current!)) set(false);
    }
    document.addEventListener("pointerdown", outside, true);
    return () => document.removeEventListener("pointerdown", outside, true);
  }, [open]);
  const current = options.find((x) => x.value === value)!;
  return (
    <div
      ref={container}
      className="pick"
      onBlur={(e) => {
        if (!e.currentTarget.contains(e.relatedTarget)) set(false);
      }}
      onKeyDown={(e) => {
        if (e.key === "Escape") close();
        if (["ArrowUp", "ArrowDown"].includes(e.key)) {
          e.preventDefault();
          const nodes = Array.from(
            container.current!.querySelectorAll("button"),
          );
          const i = nodes.indexOf(e.target as HTMLButtonElement);
          if (!open) {
            set(true);
            requestAnimationFrame(() =>
              container.current?.querySelectorAll("button")[1]?.focus(),
            );
          } else
            nodes[
              (i + nodes.length + (e.key === "ArrowUp" ? -1 : 1)) % nodes.length
            ]?.focus();
        }
      }}
    >
      <Button
        ref={button}
        variant="ghost"
        size="sm"
        className="pick-trigger"
        aria-label={label + ", " + current.label}
        aria-expanded={open}
        onClick={() => {
          const r = button.current!.getBoundingClientRect();
          setUp(
            window.innerHeight - r.bottom < options.length * 58 + 50 &&
              r.top > options.length * 58 + 50,
          );
          set(!open);
        }}
      >
        <Icon size={16} />
        <span className={short ? "wide-label" : ""}>{current.label}</span>
        {short && <span className="compact-label">{short}</span>}
        <ChevronDown size={14} />
      </Button>
      {open && (
        <motion.div
          className={"pop " + (up ? "above" : "")}
          initial={{ opacity: 0, y: 3 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.13 }}
        >
          <div className="pop-cap">{label}</div>
          {options.map((o) => (
            <button
              key={o.value}
              onClick={() => {
                choose(o.value);
                close();
              }}
            >
              <div>
                <strong>{o.label}</strong>
                {o.desc && <small>{o.desc}</small>}
              </div>
              {o.value === value && <Check size={16} />}
            </button>
          ))}
        </motion.div>
      )}
    </div>
  );
}
export function Modal({
  title,
  close,
  children,
}: {
  title: string;
  close: () => void;
  children: ReactNode;
}) {
  const ref = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const el = ref.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return (
    <dialog
      ref={ref}
      aria-label={title}
      onCancel={close}
      onClick={(e) => {
        if (e.target === ref.current) close();
      }}
    >
      <div className="modal">
        <div className="flex items-center justify-between gap-3">
          <h2>{title}</h2>
          <IconBtn label="Kapat" onClick={close}>
            <X />
          </IconBtn>
        </div>
        {children}
      </div>
    </dialog>
  );
}
