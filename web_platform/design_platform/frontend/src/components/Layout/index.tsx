import React, { useMemo, useState } from 'react';
import { Layout as AntLayout, Menu, theme, Breadcrumb, Space, Avatar, Dropdown } from 'antd';
import { useNavigate, useLocation } from 'react-router-dom';
import {
  DashboardOutlined,
  DatabaseOutlined,
  ExperimentOutlined,
  RobotOutlined,
  BarChartOutlined,
  BulbOutlined,
  ThunderboltOutlined,
  TeamOutlined,
  FileImageOutlined,
  CustomerServiceOutlined,
} from '@ant-design/icons';

const { Header, Sider, Content } = AntLayout;

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const [collapsed, setCollapsed] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();
  const {
    token: { colorBgContainer },
  } = theme.useToken();

  const menuItems = [
    {
      key: '/dashboard',
      icon: <DashboardOutlined />,
      label: '仪表板',
    },
    {
      key: '/dashboard/training',
      icon: <RobotOutlined />,
      label: '模型训练',
    },
    {
      key: '/dashboard/multiagent',
      icon: <TeamOutlined />,
      label: '多智能体协同',
    },
    {
      key: '/datasets',
      icon: <DatabaseOutlined />,
      label: '数据集管理',
    },
    {
      key: '/experiments',
      icon: <ExperimentOutlined />,
      label: '实验管理',
    },
    {
      key: '/analysis',
      icon: <BarChartOutlined />,
      label: '结果分析',
    },
    {
      key: '/cognitive-diagnosis-center',
      icon: <BulbOutlined />,
      label: '诊断与规划中心',
    },
    {
      key: '/teacher-assistant',
      icon: <CustomerServiceOutlined />,
      label: '教师助手',
    },
    { type: 'divider' as any },
    {
      key: '/api-test-new',
      icon: <BarChartOutlined />,
      label: 'API诊断',
    },
  ];

  const handleMenuClick = ({ key }: { key: string }) => {
    navigate(key);
  };

  return (
    <AntLayout style={{ minHeight: '100vh', background: '#ffffff' }}>
      <Sider trigger={null} collapsible collapsed={collapsed}>
        <div className="demo-logo-vertical" style={{
          height: 40,
          margin: 16,
          background: 'rgba(255, 255, 255, 0.18)',
          borderRadius: 8,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          color: 'white',
          fontWeight: 600,
          letterSpacing: 0.5
        }}>
          {collapsed ? 'Edu' : 'EduBrain 设计平台'}
        </div>
        <Menu
          theme="dark"
          mode="inline"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={handleMenuClick}
          style={{ borderInlineEnd: 0 }}
        />
      </Sider>
      <AntLayout style={{ background: '#ffffff' }}>
        <Header style={{
          padding: 0,
          background: colorBgContainer,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          paddingInline: 16,
          boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
            <h2 style={{ margin: 0, color: '#1677ff', fontWeight: 600, fontSize: 18 }}>
              知擎EduBrain 认知诊断与学习规划系统
            </h2>
          </div>
          <Space size={16}>
            <Breadcrumb
              items={location.pathname
                .split('/')
                .filter(Boolean)
                .map((seg, idx, arr) => ({
                  title: seg === 'dashboard' ? '仪表板' : seg === 'datasets' ? '数据集' : seg === 'experiments' ? '实验' : seg === 'analysis' ? '结果分析' : seg,
                  href: '/' + arr.slice(0, idx + 1).join('/'),
                }))}
            />
            <Dropdown
              menu={{
                items: [
                  { key: 'profile', label: '个人中心' },
                  { key: 'settings', label: '系统设置' },
                  { type: 'divider' as const },
                  { key: 'logout', label: '退出登录' },
                ],
              }}
            >
              <Avatar style={{ backgroundColor: '#1677ff' }}>E</Avatar>
            </Dropdown>
          </Space>
        </Header>
        <Content
          style={{
            margin: 0,
            padding: 0,
            minHeight: 360,
            background: '#ffffff',
          }}
        >
          {children}
        </Content>
      </AntLayout>
    </AntLayout>
  );
};

export default Layout;
