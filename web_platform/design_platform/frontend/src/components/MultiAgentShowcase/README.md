# MultiAgentShowcase 组件

## 概述

炫酷的多智能体协同展示组件，用于可视化三个智能体的协作过程。

## 特性

- 🎨 渐变背景和网格纹理
- 💫 智能体状态动画效果
- 🔄 数据流动粒子动画
- 📊 实时进度和状态指示
- 📱 响应式设计

## 使用方法

```tsx
import MultiAgentShowcase from "./components/MultiAgentShowcase";

const agents = [
  {
    name: "数据增强智能体",
    status: "running",
    progress: 75,
    startTime: "14:32:15",
    tools: [
      "collect_dkg_data",
      "generate_educational_descriptions",
      "process_semantic_embeddings_robust",
    ],
  },
  // ... 其他智能体
];

<MultiAgentShowcase agents={agents} currentStep={0} isRunning={true} />;
```

## Props

| 属性        | 类型          | 描述           |
| ----------- | ------------- | -------------- |
| agents      | AgentStatus[] | 智能体状态数组 |
| currentStep | number        | 当前执行步骤   |
| isRunning   | boolean       | 是否正在运行   |

## AgentStatus 接口

```typescript
interface AgentStatus {
  name: string;
  status: "waiting" | "running" | "completed" | "error";
  progress: number;
  startTime?: string;
  endTime?: string;
  tools: string[];
  result?: any;
}
```

## 动画效果

1. **脉冲动画**: 运行中的智能体会有脉冲环效果
2. **发光效果**: 活跃状态的智能体会有发光边框
3. **数据流动**: 连接线上的粒子流动动画
4. **状态转换**: 平滑的状态切换动画

## 样式定制

组件使用 CSS 模块，可以通过修改 `index.css` 文件来定制样式：

- `.multiagent-showcase`: 主容器样式
- `.agent-card`: 智能体卡片样式
- `.connection-line`: 连接线样式
- `.flow-particle`: 流动粒子样式

## 响应式设计

- 桌面端: 水平排列的智能体卡片
- 平板端: 垂直排列，隐藏连接线
- 移动端: 单列布局，优化触摸体验
