import React, { useEffect, useRef, useState } from 'react';
import { Card, Button, Space, Tag, Tooltip, Select, Slider, Switch } from 'antd';
import { 
  PlayCircleOutlined, 
  PauseCircleOutlined, 
  ReloadOutlined,
  FullscreenOutlined,
  SettingOutlined,
  UserOutlined,
  FileTextOutlined,
  BulbOutlined
} from '@ant-design/icons';
import * as d3 from 'd3';

const { Option } = Select;

interface Node {
  id: string;
  type: 'student' | 'question' | 'knowledge';
  name: string;
  x?: number;
  y?: number;
  fx?: number | null;
  fy?: number | null;
  group?: number;
  value?: number;
  level?: number; // 学习水平/难度等级
  confidence?: number; // 置信度
  importance?: number; // 重要性权重
  lastUpdated?: number; // 最后更新时间
  trend?: 'up' | 'down' | 'stable'; // 趋势
}

interface Link {
  source: string | Node;
  target: string | Node;
  type: 'correct' | 'incorrect' | 'mastery' | 'requires' | 'similarity' | 'prerequisite' | 'recommendation';
  value: number;
  strength?: number;
  confidence?: number; // 关系置信度
  weight?: number; // 权重
  direction?: 'bidirectional' | 'unidirectional'; // 方向性
}

interface GraphData {
  nodes: Node[];
  links: Link[];
}

interface DynamicKnowledgeGraphProps {
  width?: number;
  height?: number;
  data?: GraphData;
  onNodeClick?: (node: Node) => void;
  onLinkClick?: (link: Link) => void;
}

const DynamicKnowledgeGraph: React.FC<DynamicKnowledgeGraphProps> = ({
  width = 800,
  height = 600,
  data,
  onNodeClick,
  onLinkClick
}) => {
  const svgRef = useRef<SVGSVGElement>(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [selectedNodeType, setSelectedNodeType] = useState<string>('all');
  const [selectedLinkType, setSelectedLinkType] = useState<string>('all');
  const [linkStrength, setLinkStrength] = useState(0.3);
  const [showLabels, setShowLabels] = useState(true);
  const [currentData, setCurrentData] = useState<GraphData>(data || generateSampleData());

  // 生成示例数据 - 智能化版本
  function generateSampleData(): GraphData {
    const studentNames = ['张明', '李华', '王芳', '刘强', '陈静', '赵磊', '孙丽', '周杰', '吴敏', '郑浩', '朱琳', '马超'];
    const students = Array.from({ length: 12 }, (_, i) => ({
      id: `student_${i}`,
      type: 'student' as const,
      name: studentNames[i],
      group: Math.floor(i / 4),
      value: Math.random() * 80 + 40,
      level: Math.floor(Math.random() * 5) + 1, // 1-5级
      confidence: Math.random() * 0.4 + 0.6, // 0.6-1.0
      importance: Math.random() * 0.5 + 0.5,
      lastUpdated: Date.now() - Math.random() * 86400000, // 最近24小时内
      trend: ['up', 'down', 'stable'][Math.floor(Math.random() * 3)] as 'up' | 'down' | 'stable'
    }));

    const questionTopics = ['函数', '几何', '代数', '概率', '统计', '微积分', '三角函数', '数列', '不等式', '向量', '矩阵', '导数', '积分', '极限', '复数'];
    const questions = Array.from({ length: 15 }, (_, i) => ({
      id: `question_${i}`,
      type: 'question' as const,
      name: `${questionTopics[i]}题${i + 1}`,
      group: Math.floor(i / 5),
      value: Math.random() * 60 + 30,
      level: Math.floor(Math.random() * 5) + 1,
      confidence: Math.random() * 0.3 + 0.7,
      importance: Math.random() * 0.6 + 0.4,
      lastUpdated: Date.now() - Math.random() * 172800000,
      trend: ['up', 'down', 'stable'][Math.floor(Math.random() * 3)] as 'up' | 'down' | 'stable'
    }));

    const knowledgeAreas = ['基础代数', '函数理论', '几何原理', '概率统计', '微积分基础', '三角函数', '数列极限', '向量空间'];
    const knowledge = Array.from({ length: 8 }, (_, i) => ({
      id: `knowledge_${i}`,
      type: 'knowledge' as const,
      name: knowledgeAreas[i],
      group: i,
      value: Math.random() * 100 + 60,
      level: Math.floor(Math.random() * 5) + 1,
      confidence: Math.random() * 0.2 + 0.8,
      importance: Math.random() * 0.4 + 0.6,
      lastUpdated: Date.now() - Math.random() * 259200000,
      trend: ['up', 'down', 'stable'][Math.floor(Math.random() * 3)] as 'up' | 'down' | 'stable'
    }));

    const nodes = [...students, ...questions, ...knowledge];

    const links: Link[] = [];

    // 学生-题目连接（答对/答错）- 基于能力匹配
    students.forEach(student => {
      const numQuestions = Math.floor(Math.random() * 4) + 3;
      // 根据学生水平选择合适难度的题目
      const suitableQuestions = questions.filter(q => Math.abs(q.level! - student.level!) <= 2);
      const selectedQuestions = suitableQuestions.sort(() => 0.5 - Math.random()).slice(0, numQuestions);

      selectedQuestions.forEach(question => {
        // 基于能力差距计算正确率
        const levelDiff = Math.abs(question.level! - student.level!);
        const correctProb = Math.max(0.2, 0.9 - levelDiff * 0.15);
        const isCorrect = Math.random() < correctProb;

        links.push({
          source: student.id,
          target: question.id,
          type: isCorrect ? 'correct' : 'incorrect',
          value: Math.random() * 0.8 + 0.2,
          strength: isCorrect ? 0.9 : 0.5,
          confidence: Math.random() * 0.3 + 0.7,
          weight: isCorrect ? student.confidence! * question.confidence! : 0.3,
          direction: 'unidirectional'
        });
      });
    });

    // 学生-知识点连接（掌握程度）- 智能评估
    students.forEach(student => {
      const numKnowledge = Math.floor(Math.random() * 3) + 2;
      const selectedKnowledge = knowledge.sort(() => 0.5 - Math.random()).slice(0, numKnowledge);

      selectedKnowledge.forEach(kn => {
        const masteryLevel = Math.min(1.0, student.level! / 5 + Math.random() * 0.3);
        links.push({
          source: student.id,
          target: kn.id,
          type: 'mastery',
          value: masteryLevel,
          strength: 0.7,
          confidence: student.confidence! * kn.confidence!,
          weight: masteryLevel * kn.importance!,
          direction: 'unidirectional'
        });
      });
    });

    // 题目-知识点连接（需要）- 前置关系
    questions.forEach(question => {
      const numKnowledge = Math.floor(Math.random() * 3) + 1;
      const selectedKnowledge = knowledge.sort(() => 0.5 - Math.random()).slice(0, numKnowledge);

      selectedKnowledge.forEach(kn => {
        const requirementStrength = Math.min(1.0, question.level! / 5 + Math.random() * 0.2);
        links.push({
          source: question.id,
          target: kn.id,
          type: 'requires',
          value: requirementStrength,
          strength: 0.8,
          confidence: question.confidence! * kn.confidence!,
          weight: requirementStrength * question.importance!,
          direction: 'unidirectional'
        });
      });
    });

    // 添加前置知识关系
    knowledge.forEach((kn, i) => {
      if (i > 0 && Math.random() > 0.4) {
        const prerequisite = knowledge[Math.floor(Math.random() * i)];
        links.push({
          source: prerequisite.id,
          target: kn.id,
          type: 'prerequisite',
          value: Math.random() * 0.6 + 0.4,
          strength: 0.9,
          confidence: Math.random() * 0.2 + 0.8,
          weight: kn.importance! * prerequisite.importance!,
          direction: 'unidirectional'
        });
      }
    });

    // 添加推荐关系（基于学习路径）
    students.forEach(student => {
      if (Math.random() > 0.6) {
        const weakKnowledge = knowledge.filter(kn => {
          const masteryLink = links.find(l =>
            l.source === student.id && l.target === kn.id && l.type === 'mastery'
          );
          return !masteryLink || masteryLink.value < 0.5;
        });

        if (weakKnowledge.length > 0) {
          const recommended = weakKnowledge[Math.floor(Math.random() * weakKnowledge.length)];
          links.push({
            source: student.id,
            target: recommended.id,
            type: 'recommendation',
            value: Math.random() * 0.4 + 0.6,
            strength: 0.6,
            confidence: Math.random() * 0.3 + 0.7,
            weight: recommended.importance!,
            direction: 'unidirectional'
          });
        }
      }
    });

    // 知识点-知识点连接（相似性）- 形成知识点核心
    for (let i = 0; i < knowledge.length; i++) {
      for (let j = i + 1; j < knowledge.length; j++) {
        if (Math.random() > 0.6) { // 增加知识点间连接，形成核心
          links.push({
            source: knowledge[i].id,
            target: knowledge[j].id,
            type: 'similarity',
            value: Math.random() * 0.6 + 0.4,
            strength: 0.4
          });
        }
      }
    }

    return { nodes, links };
  }

  // 智能节点颜色配置 - 基于状态和趋势
  const getNodeColor = (node: Node) => {
    const baseColors = {
      student: '#1677ff',
      question: '#52c41a',
      knowledge: '#fa8c16'
    };

    let color = baseColors[node.type] || '#8c8c8c';

    // 根据趋势调整颜色亮度
    if (node.trend === 'up') {
      color = d3.color(color)?.brighter(0.3)?.toString() || color;
    } else if (node.trend === 'down') {
      color = d3.color(color)?.darker(0.3)?.toString() || color;
    }

    return color;
  };

  // 智能连接颜色配置 - 基于置信度和权重
  const getLinkColor = (link: Link) => {
    const baseColors = {
      correct: '#52c41a',
      incorrect: '#ff4d4f',
      mastery: '#722ed1',
      requires: '#13c2c2',
      similarity: '#fa541c',
      prerequisite: '#1890ff',
      recommendation: '#f759ab'
    };

    let color = baseColors[link.type] || '#d9d9d9';

    // 根据置信度调整透明度
    const confidence = link.confidence || 0.5;
    const opacity = Math.max(0.3, confidence);

    return d3.color(color)?.copy({opacity})?.toString() || color;
  };

  // 过滤数据
  const getFilteredData = (): GraphData => {
    let filteredNodes = currentData.nodes;
    let filteredLinks = currentData.links;

    // 过滤节点
    if (selectedNodeType !== 'all') {
      filteredNodes = filteredNodes.filter(node => node.type === selectedNodeType);
      const nodeIds = new Set(filteredNodes.map(node => node.id));
      filteredLinks = filteredLinks.filter(link => 
        nodeIds.has(typeof link.source === 'string' ? link.source : link.source.id) &&
        nodeIds.has(typeof link.target === 'string' ? link.target : link.target.id)
      );
    }

    // 过滤连接
    if (selectedLinkType !== 'all') {
      filteredLinks = filteredLinks.filter(link => link.type === selectedLinkType);
      const linkedNodeIds = new Set();
      filteredLinks.forEach(link => {
        linkedNodeIds.add(typeof link.source === 'string' ? link.source : link.source.id);
        linkedNodeIds.add(typeof link.target === 'string' ? link.target : link.target.id);
      });
      filteredNodes = filteredNodes.filter(node => linkedNodeIds.has(node.id));
    }

    return { nodes: filteredNodes, links: filteredLinks };
  };

  useEffect(() => {
    if (!svgRef.current) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll("*").remove();

    const filteredData = getFilteredData();
    
    // 创建力导向图 - 星团布局
    const simulation = d3.forceSimulation(filteredData.nodes)
      .force("link", d3.forceLink(filteredData.links)
        .id((d: any) => d.id)
        .strength(linkStrength * 0.6) // 适中的连接强度
        .distance(80)) // 增加连接距离，避免过于拥挤
      .force("charge", d3.forceManyBody().strength(-300)) // 增强排斥力，让节点分散
      .force("center", d3.forceCenter(width / 2, height / 2))
      .force("collision", d3.forceCollide().radius((d: any) => {
        const baseSize = Math.sqrt(d.value || 50) / 2 + 8;
        const importanceMultiplier = (d.importance || 0.5) * 0.5 + 0.75;
        return baseSize * importanceMultiplier + 5; // 动态碰撞半径
      }))
      .force("x", d3.forceX(width / 2).strength(0.05)) // 减弱向心力
      .force("y", d3.forceY(height / 2).strength(0.05)); // 减弱向心力

    // 定义箭头标记
    const defs = svg.append("defs");

    ['correct', 'incorrect', 'mastery', 'requires', 'prerequisite', 'recommendation'].forEach(type => {
      const colors: Record<string, string> = {
        correct: '#52c41a',
        incorrect: '#ff4d4f',
        mastery: '#722ed1',
        requires: '#13c2c2',
        prerequisite: '#1890ff',
        recommendation: '#f759ab'
      };

      defs.append("marker")
        .attr("id", `arrow-${type}`)
        .attr("viewBox", "0 -5 10 10")
        .attr("refX", 8)
        .attr("refY", 0)
        .attr("markerWidth", 4)
        .attr("markerHeight", 4)
        .attr("orient", "auto")
        .attr("markerUnits", "strokeWidth")
        .append("path")
        .attr("d", "M0,-5L10,0L0,5")
        .attr("fill", colors[type] || '#d9d9d9')
        .attr("stroke", "none");
    });

    // 创建连接
    const link = svg.append("g")
      .selectAll("line")
      .data(filteredData.links)
      .enter().append("line")
      .attr("stroke", d => getLinkColor(d))
      .attr("stroke-opacity", d => {
        const confidence = d.confidence || 0.5;
        const weight = d.weight || 0.5;
        return Math.max(0.3, confidence * weight);
      })
      .attr("stroke-width", d => {
        const baseWidth = Math.sqrt(d.value * 4) + 1;
        const importance = (d.weight || 0.5) * 0.5 + 0.75;
        return baseWidth * importance;
      })
      .attr("stroke-dasharray", d => {
        // 推荐关系使用虚线
        return d.type === 'recommendation' ? "5,5" : "none";
      })
      .attr("marker-end", d => {
        // 单向关系显示箭头
        return d.direction === 'unidirectional' ? `url(#arrow-${d.type})` : null;
      })
      .style("cursor", "pointer")
      .on("click", (event, d) => {
        onLinkClick?.(d);
      })
      .on("mouseover", function(event, d: Link) {
        // 悬停时高亮连接
        d3.select(this)
          .attr("stroke-opacity", 0.9)
          .attr("stroke-width", (Math.sqrt(d.value * 4) + 1) * 1.5);
      })
      .on("mouseout", function(event, d: Link) {
        // 恢复原状
        const confidence = d.confidence || 0.5;
        const weight = d.weight || 0.5;
        const baseWidth = Math.sqrt(d.value * 4) + 1;
        const importance = (d.weight || 0.5) * 0.5 + 0.75;

        d3.select(this)
          .attr("stroke-opacity", Math.max(0.3, confidence * weight))
          .attr("stroke-width", baseWidth * importance);
      });

    // 创建节点组
    const nodeGroup = svg.append("g").selectAll("g")
      .data(filteredData.nodes)
      .enter().append("g")
      .style("cursor", "pointer")
      .on("click", (event, d) => {
        onNodeClick?.(d);
      })
      .call(d3.drag<SVGGElement, Node>()
        .on("start", (event, d) => {
          if (!event.active) simulation.alphaTarget(0.3).restart();
          d.fx = d.x;
          d.fy = d.y;
        })
        .on("drag", (event, d) => {
          d.fx = event.x;
          d.fy = event.y;
        })
        .on("end", (event, d) => {
          if (!event.active) simulation.alphaTarget(0);
          d.fx = null;
          d.fy = null;
        }));

    // 主节点圆圈
    const node = nodeGroup.append("circle")
      .attr("r", d => {
        const baseSize = Math.sqrt(d.value || 50) / 2 + 8;
        const importanceMultiplier = (d.importance || 0.5) * 0.5 + 0.75;
        return baseSize * importanceMultiplier;
      })
      .attr("fill", d => getNodeColor(d))
      .attr("stroke", d => {
        // 根据置信度调整边框颜色
        const confidence = d.confidence || 0.5;
        return confidence > 0.8 ? "#52c41a" : confidence > 0.6 ? "#faad14" : "#ff4d4f";
      })
      .attr("stroke-width", d => {
        const confidence = d.confidence || 0.5;
        return confidence > 0.8 ? 3 : 2;
      })
      .style("filter", d => {
        // 高重要性节点添加发光效果
        return (d.importance || 0) > 0.8 ? "drop-shadow(0 0 6px rgba(255,255,255,0.6))" : "none";
      });

    // 趋势指示器
    nodeGroup.append("circle")
      .attr("r", 4)
      .attr("cx", d => {
        const baseSize = Math.sqrt(d.value || 50) / 2 + 8;
        const importanceMultiplier = (d.importance || 0.5) * 0.5 + 0.75;
        return baseSize * importanceMultiplier * 0.7;
      })
      .attr("cy", d => {
        const baseSize = Math.sqrt(d.value || 50) / 2 + 8;
        const importanceMultiplier = (d.importance || 0.5) * 0.5 + 0.75;
        return -baseSize * importanceMultiplier * 0.7;
      })
      .attr("fill", d => {
        switch (d.trend) {
          case 'up': return "#52c41a";
          case 'down': return "#ff4d4f";
          case 'stable': return "#faad14";
          default: return "#d9d9d9";
        }
      })
      .style("opacity", 0.8);

    // 等级指示器（小数字）
    nodeGroup.append("text")
      .text(d => d.level || "")
      .attr("font-size", "10px")
      .attr("font-weight", "bold")
      .attr("fill", "#fff")
      .attr("text-anchor", "middle")
      .attr("dy", "0.35em")
      .style("pointer-events", "none");

    // 创建标签
    const label = svg.append("g")
      .selectAll("text")
      .data(filteredData.nodes)
      .enter().append("text")
      .text(d => d.name)
      .attr("font-size", "12px")
      .attr("font-family", "Arial, sans-serif")
      .attr("fill", "#333")
      .attr("text-anchor", "middle")
      .attr("dy", "0.35em")
      .style("pointer-events", "none")
      .style("opacity", showLabels ? 1 : 0);

    // 更新位置
    simulation.on("tick", () => {
      link
        .attr("x1", (d: any) => d.source.x)
        .attr("y1", (d: any) => d.source.y)
        .attr("x2", (d: any) => d.target.x)
        .attr("y2", (d: any) => d.target.y);

      nodeGroup
        .attr("transform", (d: any) => `translate(${d.x},${d.y})`);

      label
        .attr("x", (d: any) => d.x)
        .attr("y", (d: any) => d.y + 25); // 标签位置稍微下移
    });

    // 动画控制
    if (isPlaying) {
      const interval = setInterval(() => {
        // 随机更新一些连接的强度
        filteredData.links.forEach(link => {
          if (Math.random() > 0.95) {
            link.value = Math.random() * 0.8 + 0.2;
          }
        });
        
        // 更新连接样式
        link.attr("stroke-width", d => Math.sqrt(d.value * 5));
      }, 1000);

      return () => clearInterval(interval);
    }

  }, [currentData, selectedNodeType, selectedLinkType, linkStrength, showLabels, isPlaying, width, height]);

  const handleRegenerate = () => {
    setCurrentData(generateSampleData());
  };

  const toggleAnimation = () => {
    setIsPlaying(!isPlaying);
  };

  return (
    <Card
      title={
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <span>动态知识图谱</span>
          <Space>
            <Button
              icon={isPlaying ? <PauseCircleOutlined /> : <PlayCircleOutlined />}
              onClick={toggleAnimation}
              type={isPlaying ? "primary" : "default"}
            >
              {isPlaying ? '暂停' : '播放'}
            </Button>
            <Button icon={<ReloadOutlined />} onClick={handleRegenerate}>
              重新生成
            </Button>
          </Space>
        </div>
      }
      style={{ borderRadius: '12px' }}
      bodyStyle={{ padding: '16px' }}
    >
      {/* 控制面板 */}
      <div style={{ marginBottom: '16px', padding: '12px', background: '#fafafa', borderRadius: '8px' }}>
        <Space wrap>
          <div>
            <span style={{ marginRight: '8px' }}>节点类型:</span>
            <Select
              value={selectedNodeType}
              onChange={setSelectedNodeType}
              style={{ width: 120 }}
              size="small"
            >
              <Option value="all">全部</Option>
              <Option value="student"><UserOutlined /> 学生</Option>
              <Option value="question"><FileTextOutlined /> 题目</Option>
              <Option value="knowledge"><BulbOutlined /> 知识点</Option>
            </Select>
          </div>
          
          <div>
            <span style={{ marginRight: '8px' }}>连接类型:</span>
            <Select
              value={selectedLinkType}
              onChange={setSelectedLinkType}
              style={{ width: 140 }}
              size="small"
            >
              <Option value="all">全部</Option>
              <Option value="correct">✓ 答对</Option>
              <Option value="incorrect">✗ 答错</Option>
              <Option value="mastery">🎯 掌握</Option>
              <Option value="requires">📋 需要</Option>
              <Option value="similarity">🔗 相似</Option>
              <Option value="prerequisite">📚 前置</Option>
              <Option value="recommendation">💡 推荐</Option>
            </Select>
          </div>

          <div>
            <span style={{ marginRight: '8px' }}>连接强度:</span>
            <Slider
              min={0.1}
              max={1}
              step={0.1}
              value={linkStrength}
              onChange={setLinkStrength}
              style={{ width: 100 }}
            />
          </div>

          <div>
            <span style={{ marginRight: '8px' }}>显示标签:</span>
            <Switch
              checked={showLabels}
              onChange={setShowLabels}
              size="small"
            />
          </div>
        </Space>
      </div>

      {/* 图例 */}
      <div style={{ marginBottom: '16px', padding: '8px', background: '#f0f9ff', borderRadius: '6px' }}>
        <div style={{ fontSize: '12px', fontWeight: 'bold', marginBottom: '8px' }}>图例说明:</div>
        <Space wrap>
          <Tag color="blue" icon={<UserOutlined />}>学生节点</Tag>
          <Tag color="green" icon={<FileTextOutlined />}>题目节点</Tag>
          <Tag color="orange" icon={<BulbOutlined />}>知识点节点</Tag>
          <Tag color="green">答对</Tag>
          <Tag color="red">答错</Tag>
          <Tag color="purple">掌握</Tag>
          <Tag color="cyan">需要</Tag>
          <Tag color="volcano">相似</Tag>
        </Space>
      </div>

      {/* SVG 图谱 */}
      <div style={{ border: '1px solid #e5e7eb', borderRadius: '8px', overflow: 'hidden' }}>
        <svg
          ref={svgRef}
          width={width}
          height={height}
          style={{ background: '#fff' }}
        />
      </div>

      {/* 统计信息 */}
      <div style={{ marginTop: '16px', padding: '8px', background: '#f6ffed', borderRadius: '6px' }}>
        <div style={{ fontSize: '12px', color: '#52c41a' }}>
          当前显示: {getFilteredData().nodes.length} 个节点, {getFilteredData().links.length} 条连接
        </div>
      </div>
    </Card>
  );
};

export default DynamicKnowledgeGraph;
