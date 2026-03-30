import React from 'react';
import './Card.css';

interface CardProps {
  children: React.ReactNode;
  title?: string;
  subtitle?: string;
  className?: string;
  hoverable?: boolean;
  onClick?: () => void;
  header?: React.ReactNode;
  footer?: React.ReactNode;
}

export const Card: React.FC<CardProps> = ({
  children,
  title,
  subtitle,
  className = '',
  hoverable = false,
  onClick,
  header,
  footer,
}) => {
  const classes = [
    'arctic-card',
    hoverable && 'arctic-card--hoverable',
    className,
  ].filter(Boolean).join(' ');

  return (
    <div className={classes} onClick={onClick}>
      {(title || subtitle || header) && (
        <div className="arctic-card__header">
          {header || (
            <>
              {title && <h3 className="arctic-card__title">{title}</h3>}
              {subtitle && <p className="arctic-card__subtitle">{subtitle}</p>}
            </>
          )}
        </div>
      )}
      <div className="arctic-card__body">{children}</div>
      {footer && <div className="arctic-card__footer">{footer}</div>}
    </div>
  );
};
