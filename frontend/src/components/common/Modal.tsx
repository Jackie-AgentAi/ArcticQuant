import React, { useEffect, useCallback } from 'react';
import './Modal.css';

interface ModalProps {
  visible: boolean;
  title?: string;
  onClose: () => void;
  children: React.ReactNode;
  width?: string | number;
  footer?: React.ReactNode;
  closable?: boolean;
  maskClosable?: boolean;
  destroyOnClose?: boolean;
}

export const Modal: React.FC<ModalProps> = ({
  visible,
  title,
  onClose,
  children,
  width = 520,
  footer,
  closable = true,
  maskClosable = true,
  destroyOnClose = true,
}) => {
  const handleKeyDown = useCallback(
    (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    },
    [onClose]
  );

  useEffect(() => {
    if (visible) {
      document.addEventListener('keydown', handleKeyDown);
      document.body.style.overflow = 'hidden';
    }
    return () => {
      document.removeEventListener('keydown', handleKeyDown);
      document.body.style.overflow = '';
    };
  }, [visible, handleKeyDown]);

  if (!visible) {
    return null;
  }

  return (
    <div className="arctic-modal__mask" onClick={maskClosable ? onClose : undefined}>
      <div
        className="arctic-modal__content"
        style={{ width }}
        onClick={(e) => e.stopPropagation()}
      >
        <div className="arctic-modal__header">
          <h3 className="arctic-modal__title">{title}</h3>
          {closable && (
            <button className="arctic-modal__close" onClick={onClose}>
              ×
            </button>
          )}
        </div>
        <div className="arctic-modal__body">{children}</div>
        {footer && <div className="arctic-modal__footer">{footer}</div>}
      </div>
    </div>
  );
};

interface ConfirmModalProps {
  visible: boolean;
  title: string;
  content: React.ReactNode;
  onConfirm: () => void;
  onCancel: () => void;
  confirmText?: string;
  cancelText?: string;
  danger?: boolean;
}

export const ConfirmModal: React.FC<ConfirmModalProps> = ({
  visible,
  title,
  content,
  onConfirm,
  onCancel,
  confirmText = '确认',
  cancelText = '取消',
  danger = false,
}) => {
  return (
    <Modal visible={visible} title={title} onClose={onCancel} footer={null}>
      <div className="arctic-confirm__content">{content}</div>
      <div className="arctic-confirm__footer">
        <button className="arctic-confirm__btn arctic-confirm__btn--cancel" onClick={onCancel}>
          {cancelText}
        </button>
        <button
          className={`arctic-confirm__btn arctic-confirm__btn--${danger ? 'danger' : 'primary'}`}
          onClick={onConfirm}
        >
          {confirmText}
        </button>
      </div>
    </Modal>
  );
};
