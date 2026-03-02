import React from 'react';
import { notification } from 'antd';
import { CheckCircleOutlined, ExclamationCircleOutlined, InfoCircleOutlined, CloseCircleOutlined } from '@ant-design/icons';

interface ProcessNotificationOptions {
  title: string;
  description?: string;
  duration?: number;
}

class ProcessNotification {
  static success(options: ProcessNotificationOptions) {
    notification.success({
      message: options.title,
      description: options.description,
      duration: options.duration || 4.5,
      icon: <CheckCircleOutlined style={{ color: '#52c41a' }} />,
      style: {
        borderRadius: 8,
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
      },
    });
  }

  static error(options: ProcessNotificationOptions) {
    notification.error({
      message: options.title,
      description: options.description,
      duration: options.duration || 4.5,
      icon: <CloseCircleOutlined style={{ color: '#ff4d4f' }} />,
      style: {
        borderRadius: 8,
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
      },
    });
  }

  static info(options: ProcessNotificationOptions) {
    notification.info({
      message: options.title,
      description: options.description,
      duration: options.duration || 3,
      icon: <InfoCircleOutlined style={{ color: '#1677ff' }} />,
      style: {
        borderRadius: 8,
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
      },
    });
  }

  static warning(options: ProcessNotificationOptions) {
    notification.warning({
      message: options.title,
      description: options.description,
      duration: options.duration || 4.5,
      icon: <ExclamationCircleOutlined style={{ color: '#faad14' }} />,
      style: {
        borderRadius: 8,
        boxShadow: '0 4px 12px rgba(0,0,0,0.08)',
      },
    });
  }
}

export default ProcessNotification;
