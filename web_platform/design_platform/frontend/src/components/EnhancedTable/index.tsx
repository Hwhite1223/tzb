import React from 'react';
import { Table, TableProps, Empty, Button } from 'antd';
import { DatabaseOutlined } from '@ant-design/icons';
import EmptyState from '../EmptyState';

interface EnhancedTableProps<T> extends TableProps<T> {
  emptyTitle?: string;
  emptyDescription?: string;
  emptyActionText?: string;
  onEmptyAction?: () => void;
  showEnhancedPagination?: boolean;
}

function EnhancedTable<T extends Record<string, any>>({
  emptyTitle = '暂无数据',
  emptyDescription,
  emptyActionText,
  onEmptyAction,
  showEnhancedPagination = true,
  pagination,
  locale,
  size = 'middle',
  ...props
}: EnhancedTableProps<T>) {
  // 统一的分页配置
  const enhancedPagination = showEnhancedPagination && pagination !== false ? {
    showSizeChanger: true,
    showQuickJumper: true,
    showTotal: (total: number, range: [number, number]) => 
      `第 ${range[0]}-${range[1]} 条，共 ${total} 条`,
    pageSizeOptions: ['10', '20', '50', '100'],
    size: 'default' as const,
    ...pagination
  } : pagination;

  // 统一的空状态配置
  const enhancedLocale = {
    emptyText: (
      <EmptyState
        title={emptyTitle}
        description={emptyDescription}
        actionText={emptyActionText}
        onAction={onEmptyAction}
      />
    ),
    ...locale
  };

  return (
    <Table
      {...props}
      size={size}
      pagination={enhancedPagination}
      locale={enhancedLocale}
      style={{
        ...props.style
      }}
      className={`enhanced-table ${props.className || ''}`}
    />
  );
}

export default EnhancedTable;
