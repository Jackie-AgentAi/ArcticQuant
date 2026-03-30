import React from 'react';
import './Button.css';

interface ButtonProps {
  children: React.ReactNode;
  variant?: 'primary' | 'secondary' | 'success' | 'danger' | 'ghost';
  size?: 'small' | 'medium' | 'large';
  disabled?: boolean;
  loading?: boolean;
  fullWidth?: boolean;
  onClick?: () => void;
  type?: 'button' | 'submit' | 'reset';
}

export const Button: React.FC<ButtonProps> = ({
  children,
  variant = 'primary',
  size = 'medium',
  disabled = false,
  loading = false,
  fullWidth = false,
  onClick,
  type = 'button',
}) => {
  const classNames = [
    'arctic-button',
    `arctic-button--${variant}`,
    `arctic-button--${size}`,
    fullWidth && 'arctic-button--full-width',
    loading && 'arctic-button--loading',
  ]
    .filter(Boolean)
    .join(' ');

  return (
    <button
      type={type}
      className={classNames}
      disabled={disabled || loading}
      onClick={onClick}
    >
      {loading && <span className="arctic-button__spinner" />}
      <span className={loading ? 'arctic-button__text--hidden' : ''}>
        {children}
      </span>
    </button>
  );
};
