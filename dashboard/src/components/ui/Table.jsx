import { useState, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { ChevronUp, ChevronDown, ChevronsUpDown, Search } from 'lucide-react';

export default function Table({
  columns,
  data,
  sortable = true,
  searchable = false,
  searchPlaceholder = 'Search...',
  emptyMessage = 'No data available',
  loading = false,
  onRowClick,
  selectedRow,
  maxHeight
}) {
  const [sortConfig, setSortConfig] = useState({ key: null, direction: 'asc' });
  const [searchQuery, setSearchQuery] = useState('');

  const handleSort = (key) => {
    if (!sortable) return;
    setSortConfig(prev => ({
      key,
      direction: prev.key === key && prev.direction === 'asc' ? 'desc' : 'asc'
    }));
  };

  const filteredData = useMemo(() => {
    if (!searchQuery) return data;
    return data.filter(row =>
      columns.some(col => {
        const value = row[col.key];
        return value?.toString().toLowerCase().includes(searchQuery.toLowerCase());
      })
    );
  }, [data, searchQuery, columns]);

  const sortedData = useMemo(() => {
    if (!sortConfig.key) return filteredData;
    return [...filteredData].sort((a, b) => {
      const aVal = a[sortConfig.key];
      const bVal = b[sortConfig.key];
      if (aVal < bVal) return sortConfig.direction === 'asc' ? -1 : 1;
      if (aVal > bVal) return sortConfig.direction === 'asc' ? 1 : -1;
      return 0;
    });
  }, [filteredData, sortConfig]);

  const getSortIcon = (key) => {
    if (sortConfig.key !== key) return <ChevronsUpDown size={14} />;
    return sortConfig.direction === 'asc' ? <ChevronUp size={14} /> : <ChevronDown size={14} />;
  };

  if (loading) {
    return (
      <div className="table-container">
        <div className="table-loading">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="skeleton table-row-skeleton" />
          ))}
        </div>
        <style>{`
          .table-loading {
            display: flex;
            flex-direction: column;
            gap: var(--space-2);
            padding: var(--space-4);
          }
          .table-row-skeleton {
            height: 48px;
            border-radius: var(--radius-md);
          }
        `}</style>
      </div>
    );
  }

  return (
    <div className="table-container">
      {searchable && (
        <div className="table-search">
          <Search size={16} className="search-icon" />
          <input
            type="text"
            placeholder={searchPlaceholder}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
        </div>
      )}

      <div className="table-wrapper" style={{ maxHeight }}>
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((col) => (
                <th
                  key={col.key}
                  onClick={() => col.sortable !== false && handleSort(col.key)}
                  className={sortable && col.sortable !== false ? 'sortable' : ''}
                  style={{ width: col.width }}
                >
                  <div className="th-content">
                    <span>{col.label}</span>
                    {sortable && col.sortable !== false && getSortIcon(col.key)}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            <AnimatePresence mode="popLayout">
              {sortedData.length > 0 ? (
                sortedData.map((row, index) => (
                  <motion.tr
                    key={row.id || index}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -10 }}
                    transition={{ duration: 0.2, delay: index * 0.02 }}
                    onClick={() => onRowClick?.(row)}
                    className={`
                      ${onRowClick ? 'clickable' : ''}
                      ${selectedRow?.id === row.id ? 'selected' : ''}
                    `}
                  >
                    {columns.map((col) => (
                      <td key={col.key}>
                        {col.render ? col.render(row[col.key], row) : row[col.key]}
                      </td>
                    ))}
                  </motion.tr>
                ))
              ) : (
                <tr className="empty-row">
                  <td colSpan={columns.length}>
                    <div className="empty-state">{emptyMessage}</div>
                  </td>
                </tr>
              )}
            </AnimatePresence>
          </tbody>
        </table>
      </div>

      <style>{`
        .table-container {
          background: var(--color-bg-card);
          border: 1px solid var(--color-border-primary);
          border-radius: var(--radius-xl);
          overflow: hidden;
        }

        .table-search {
          position: relative;
          padding: var(--space-4);
          border-bottom: 1px solid var(--color-border-secondary);
        }

        .table-search .search-icon {
          position: absolute;
          left: calc(var(--space-4) + var(--space-3));
          top: 50%;
          transform: translateY(-50%);
          color: var(--color-text-muted);
        }

        .table-search input {
          width: 100%;
          max-width: 300px;
          padding-left: var(--space-10);
        }

        .table-wrapper {
          overflow: auto;
        }

        .data-table {
          width: 100%;
          border-collapse: collapse;
        }

        .data-table thead {
          position: sticky;
          top: 0;
          background: var(--color-bg-secondary);
          z-index: 1;
        }

        .data-table th {
          text-align: left;
          padding: var(--space-4);
          font-size: var(--text-xs);
          font-weight: var(--font-semibold);
          color: var(--color-text-tertiary);
          text-transform: uppercase;
          letter-spacing: 0.05em;
          border-bottom: 1px solid var(--color-border-secondary);
          white-space: nowrap;
        }

        .data-table th.sortable {
          cursor: pointer;
          user-select: none;
          transition: color var(--transition-fast);
        }

        .data-table th.sortable:hover {
          color: var(--color-accent-quantum-light);
        }

        .th-content {
          display: flex;
          align-items: center;
          gap: var(--space-2);
        }

        .data-table td {
          padding: var(--space-4);
          font-size: var(--text-sm);
          color: var(--color-text-primary);
          border-bottom: 1px solid var(--color-border-secondary);
          vertical-align: middle;
        }

        .data-table tbody tr {
          transition: background var(--transition-fast);
        }

        .data-table tbody tr:hover {
          background: var(--color-bg-glass);
        }

        .data-table tbody tr.clickable {
          cursor: pointer;
        }

        .data-table tbody tr.selected {
          background: rgba(124, 58, 237, 0.1);
        }

        .data-table tbody tr:last-child td {
          border-bottom: none;
        }

        .empty-row td {
          padding: 0;
        }

        .empty-state {
          padding: var(--space-12);
          text-align: center;
          color: var(--color-text-muted);
          font-size: var(--text-sm);
        }
      `}</style>
    </div>
  );
}
