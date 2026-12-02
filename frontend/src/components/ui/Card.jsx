export function Card({ children, as: Tag = "div", className = "", ...props }) {
  return (
    <Tag className={`sp-card ${className}`.trim()} {...props}>
      {children}
    </Tag>
  );
}

export function CardHeader({ children, className = "" }) {
  return <div className={`sp-card__header ${className}`.trim()}>{children}</div>;
}

export function CardBody({ children, className = "" }) {
  return <div className={`sp-card__body ${className}`.trim()}>{children}</div>;
}

export function CardFooter({ children, className = "" }) {
  return <div className={`sp-card__footer ${className}`.trim()}>{children}</div>;
}
