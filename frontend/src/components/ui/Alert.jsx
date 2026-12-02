import { AlertIcon } from "./Icons";

export default function Alert({
  children,
  variant = "warning",
  action,
  role = "status",
}) {
  return (
    <div className={`sp-alert sp-alert--${variant}`} role={role}>
      <span className="sp-alert__icon">
        <AlertIcon size={17} />
      </span>
      <div className="sp-alert__content">{children}</div>
      {action && <div className="sp-alert__action">{action}</div>}
    </div>
  );
}
