export default function Badge({
  children,
  variant = "neutral",
  className = "",
  ...props
}) {
  return (
    <span className={`sp-badge sp-badge--${variant} ${className}`.trim()} {...props}>
      {children}
    </span>
  );
}
