import React from 'react';
import './Table.css';

interface Column<T> {
  key: string;
  title: string;
  width?: string;
  render?: (value: any, record: T, index: number) => React.ReactNode;
  align?: 'left' | 'center' | 'right';
}

interface TableProps<T> {
  columns: Column<T>[];
  data: T[];
  rowKey?: string | ((record: T) => string);
  loading?: boolean;
  pagination?: boolean;
  pageSize?: number;
  currentPage?: number;
  onPageChange?: (page: number) => void;
  emptyText?: string;
  onRowClick?: (record: T, index: number) => void;
  striped?: boolean;
  bordered?: boolean;
}

export function Table<T extends Record<string, any>>({
  columns,
  data,
  rowKey = 'id',
  loading = false,
  pagination = false,
  pageSize = 10,
  currentPage = 1,
  onPageChange,
  emptyText = '暂无数据',
  onRowClick,
  striped = true,
  bordered = false,
}: TableProps<T>) {
  const getRowKey = (record: T, index: number): string => {
    if (typeof rowKey === 'function') {
      return rowKey(record);
    }
    return String(record[rowKey] ?? index);
  };

  const totalPages = Math.ceil(data.length / pageSize);
  const paginatedData = pagination
    ? data.slice((currentPage - 1) * pageSize, currentPage * pageSize)
    : data;

  return (
    <div className={`arctic-table-container ${bordered ? 'arctic-table--bordered' : ''}`}>
      {loading ? (
        <div className="arctic-table__loading">
          <div className="arctic-table__spinner" />
          <span>加载中...</span>
        </div>
      ) : data.length === 0 ? (
        <div className="arctic-table__empty">{emptyText}</div>
      ) : (
        <>
          <table className="arctic-table">
            <thead>
              <tr>
                {columns.map((col) => (
                  <th
                    key={col.key}
                    style={{
                      width: col.width,
                      textAlign: col.align || 'left',
                    }}
                  >
                    {col.title}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {paginatedData.map((record, index) => (
                <tr
                  key={getRowKey(record, index)}
                  onClick={() => onRowClick?.(record, index)}
                  className={
                    onRowClick
                      ? 'arctic-table__row--clickable'
                      : striped && index % 2 === 1
                      ? 'arctic-table__row--striped'
                      : ''
                  }
                >
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      style={{ textAlign: col.align || 'left' }}
                    >
                      {col.render
                        ? col.render(record[col.key], record, index)
                        : record[col.key]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>

          {pagination && totalPages > 1 && (
            <div className="arctic-table__pagination">
              <span className="arctic-table__pagination-info">
                共 {data.length} 条
              </span>
              <div className="arctic-table__pagination-buttons">
                <button
                  className="arctic-table__pagination-btn"
                  disabled={currentPage === 1}
                  onClick={() => onPageChange?.(currentPage - 1)}
                >
                  上一页
                </button>
                <span className="arctic-table__pagination-page">
                  {currentPage} / {totalPages}
                </span>
                <button
                  className="arctic-table__pagination-btn"
                  disabled={currentPage === totalPages}
                  onClick={() => onPageChange?.(currentPage + 1)}
                >
                  下一页
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
