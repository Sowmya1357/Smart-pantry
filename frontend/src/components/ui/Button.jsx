export default function Button({
  children,
  variant = "primary",
  size = "md",
  fullWidth = false,
  type = "button",
  className = "",
  ...props
}) {
  const classes = [
    "sp-btn",
    `sp-btn--${variant}`,
    `sp-btn--${size}`,
    fullWidth ? "sp-btn--full" : "",
    className,
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <button type={type} className={classes} {...props}>
      {children}
    </button>
  );
}
