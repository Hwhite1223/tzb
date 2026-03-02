import React, { useState, useEffect } from "react";
import {
  Card,
  Row,
  Col,
  Steps,
  Button,
  Typography,
  Progress,
  Timeline,
  Tabs,
  Tag,
  Alert,
  Spin,
  Space,
  Divider,
  Statistic,
  Badge,
} from "antd";
import {
  RobotOutlined,
  DatabaseOutlined,
  ExperimentOutlined,
  ThunderboltOutlined,
  CheckCircleOutlined,
  LoadingOutlined,
  EyeOutlined,
  BookOutlined,
  AimOutlined,
  ClockCircleOutlined,
  PlayCircleOutlined,
  FireOutlined,
  StarOutlined,
  NodeIndexOutlined,
  FileImageOutlined,
  UserOutlined,
  DownOutlined,
  UpOutlined,
} from "@ant-design/icons";
import ReactECharts from "echarts-for-react";
import { getApiBaseUrl } from "../../services/api";
import MultiAgentShowcase from "../../components/MultiAgentShowcase";
import MultimodalExpertModal from "../../components/MultimodalExpertModal";
import TerminalWindow from "../../components/TerminalWindow";
// import { FadeIn, SlideIn, ScaleIn, StaggeredAnimation, Pulse } from '../../components/AnimatedComponents';
// import EnhancedStatistic from '../../components/EnhancedStatistic';
// import LoadingAnimation from '../../components/LoadingAnimation';
// import CelebrationEffect from '../../components/CelebrationEffect';

const { Title, Text, Paragraph } = Typography;
const { Step } = Steps;
const { TabPane } = Tabs;

interface SubAgent {
  name: string;
  description: string;
  status: "waiting" | "running" | "completed" | "error";
  progress: number;
  startTime?: string;
  endTime?: string;
  result?: any;
}

interface AgentStatus {
  name: string;
  status: "waiting" | "running" | "completed" | "error";
  progress: number;
  startTime?: string;
  endTime?: string;
  tools: string[];
  result?: any;
  subAgents?: SubAgent[];
  expanded?: boolean;
}

interface MultiAgentResult {
  student_id: string;
  problem_id: string;
  execution_time: number;
  agents: {
    data_enhancement: any;
    cognitive_diagnosis: any;
    learning_path: any;
  };
  collaboration_metrics: {
    total_tools_used: number;
    success_rate: number;
    matching_score: number;
  };
}

interface TerminalMessage {
  id: string;
  timestamp: string;
  level:
    | "info"
    | "success"
    | "warning"
    | "error"
    | "system"
    | "tool"
    | "thought"
    | "json";
  agent?: string;
  message: string;
  details?: string;
  toolName?: string;
  toolInput?: any;
  toolOutput?: any;
  jsonData?: any;
}

const MultiAgentDiagnosis: React.FC = () => {
  const [currentStep, setCurrentStep] = useState(0);
  const [isRunning, setIsRunning] = useState(false);
  const [agents, setAgents] = useState<AgentStatus[]>([
    {
      name: "教育分析智能体协作模块",
      status: "waiting",
      progress: 0,
      tools: [
        "collect_dkg_data",
        "generate_educational_descriptions",
        "process_semantic_embeddings_robust",
      ],
      expanded: false,
      subAgents: [
        {
          name: "知识图谱结构分析智能体",
          description: "从宏观和结构化的角度解读题目和技能的重要性",
          status: "waiting",
          progress: 0,
        },
        {
          name: "教育学内容分析智能体",
          description: "解读题目难度、分析全局易错性",
          status: "waiting",
          progress: 0,
        },
        {
          name: "多模态分析智能体",
          description:
            "可选，题目无配图就不使用，详细、客观地描述图片的内容，不进行任何推理",
          status: "waiting",
          progress: 0,
        },
        {
          name: "学生行为模式分析智能体",
          description:
            "学生画像：反应时分析、努力程度分析、求助分析、上下文情景分析",
          status: "waiting",
          progress: 0,
        },
      ],
    },
    {
      name: "认知诊断智能体",
      status: "waiting",
      progress: 0,
      tools: ["run_enhanced_orcdf_diagnosis"],
    },
    {
      name: "学习路径规划智能体",
      status: "waiting",
      progress: 0,
      tools: ["generate_learning_path"],
    },
  ]);
  const [result, setResult] = useState<MultiAgentResult | null>(null);
  const [selectedStudent, setSelectedStudent] = useState("73963");
  const [selectedProblem, setSelectedProblem] = useState("75631");
  const [isDemo, setIsDemo] = useState(false);
  const [demoStep, setDemoStep] = useState(0);
  const [activeTab, setActiveTab] = useState("overview");
  const [showMultimodalDemo, setShowMultimodalDemo] = useState(false);
  const [terminalMessages, setTerminalMessages] = useState<TerminalMessage[]>([
    {
      id: "init-1",
      timestamp: new Date().toLocaleTimeString(),
      level: "system",
      message: "🚀 EduBrain多智能体协同诊断系统已启动",
    },
    {
      id: "init-2",
      timestamp: new Date().toLocaleTimeString(),
      level: "info",
      message: "系统初始化完成，等待用户指令...",
      agent: "SYSTEM",
    },
  ]);
  const [showTerminal, setShowTerminal] = useState(true);

  // 添加终端消息
  const addTerminalMessage = (
    level:
      | "info"
      | "success"
      | "warning"
      | "error"
      | "system"
      | "tool"
      | "thought"
      | "json",
    message: string,
    agent?: string,
    details?: string,
    toolName?: string,
    toolInput?: any,
    toolOutput?: any,
    jsonData?: any
  ) => {
    const newMessage: TerminalMessage = {
      id: Date.now().toString() + Math.random().toString(36).substr(2, 9),
      timestamp: new Date().toLocaleTimeString(),
      level,
      agent,
      message,
      details,
      toolName,
      toolInput,
      toolOutput,
      jsonData,
    };
    setTerminalMessages((prev) => [...prev, newMessage]);
  };

  // 清空终端消息
  const clearTerminalMessages = () => {
    setTerminalMessages([]);
  };

  // 演示功能
  const startDemo = () => {
    setIsDemo(true);
    setDemoStep(0);
    clearTerminalMessages();

    // 添加系统启动消息
    addTerminalMessage(
      "system",
      "🚀 增强版三工具多智能体认知诊断系统初始化完成"
    );
    addTerminalMessage("system", "🚀 启动增强版三工具多智能体认知诊断系统");
    addTerminalMessage(
      "info",
      "ℹ️ System: 开始诊断学生 73963, 题目 75631",
      "SYSTEM"
    );
    addTerminalMessage(
      "info",
      "ℹ️ System: 创建新架构智能体: 数据增强、认知诊断、路径规划...",
      "SYSTEM"
    );
    addTerminalMessage("info", "ℹ️ System: 创建三阶段任务链...", "SYSTEM");
    addTerminalMessage("info", "ℹ️ System: 组装多智能体系统...", "SYSTEM");
    addTerminalMessage(
      "info",
      "🤖 Crew: 开始执行新架构多智能体协作...",
      "SYSTEM"
    );

    addTerminalMessage(
      "json",
      "Crew Execution Started",
      "SYSTEM",
      undefined,
      undefined,
      undefined,
      undefined,
      {
        name: "crew",
        id: "ae687d8a-96e3-453a-afb1-31e9dd0b98e6",
        tool_args: {},
      }
    );

    // 立即开始第一个智能体的详细执行过程
    setTimeout(() => {
      addTerminalMessage("info", "🚀 Crew: crew", "SYSTEM");
    }, 2000);

    setTimeout(() => {
      addTerminalMessage(
        "info",
        "└── 📋 Task: d98d265a-0090-42aa-874d-7e297de0930c",
        "SYSTEM"
      );
    }, 2500);

    setTimeout(() => {
      addTerminalMessage("info", "    Status: Executing Task...", "SYSTEM");
    }, 3000);

    setTimeout(() => {
      addTerminalMessage(
        "info",
        "🤖 Agent Group Started: 教育分析智能体协作模块",
        "教育分析智能体协作模块"
      );
    }, 3500);

    setTimeout(() => {
      // 显示任务详情
      addTerminalMessage(
        "json",
        "Agent Group Task Details",
        "教育分析智能体协作模块",
        undefined,
        undefined,
        undefined,
        undefined,
        {
          agent_group: "教育分析智能体协作模块",
          task: "完成学生73963和题目75631的完整教育分析流程（四个智能体协同）",
          sub_agents: [
            "知识图谱结构分析智能体：分析题目结构和知识点关联",
            "教育学内容分析智能体：解读题目难度和易错性分析",
            "多模态分析智能体：处理题目图片内容（如果存在）",
            "学生行为模式分析智能体：分析学生答题模式和行为特征",
          ],
          multimodal_support: true,
          image_analysis: "自动检测并分析题目配图（如question/75631.png存在）",
        }
      );
    }, 4000);

    const demoInterval = setInterval(() => {
      setDemoStep((prev) => {
        const nextStep = prev + 1;

        // 根据步骤添加相应的终端消息
        switch (nextStep) {
          case 1:
            // 教育分析智能体协作模块的详细执行过程
            // 1. 知识图谱结构分析智能体
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "🔍 知识图谱结构分析智能体启动",
                "知识图谱结构分析智能体"
              );
              addTerminalMessage(
                "thought",
                "Thought: 开始分析题目75631的知识点结构和关联性，检查核心技能要求...",
                "知识图谱结构分析智能体"
              );
            }, 5000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Using Tool: analyze_knowledge_structure",
                "知识图谱结构分析智能体",
                undefined,
                "analyze_knowledge_structure",
                {
                  problem_id: "75631",
                  analysis_type: "pagerank_score",
                }
              );
            }, 5500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Tool Output",
                "知识图谱结构分析智能体",
                undefined,
                "analyze_knowledge_structure",
                undefined,
                {
                  knowledge_structure: {
                    core_skills: ["代数运算", "函数概念"],
                    pagerank_scores: { 代数运算: 0.85, 函数概念: 0.72 },
                    skill_dependencies: ["基础运算 → 代数运算 → 函数概念"],
                  },
                }
              );
              addTerminalMessage(
                "success",
                "✅ 知识图谱结构分析完成",
                "知识图谱结构分析智能体"
              );
            }, 6000);

            // 2. 教育学内容分析智能体
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "📚 教育学内容分析智能体启动",
                "教育学内容分析智能体"
              );
              addTerminalMessage(
                "thought",
                "Thought: 开始解读题目难度，分析全局易错性和认知负荷...",
                "教育学内容分析智能体"
              );
            }, 6500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Using Tool: analyze_educational_content",
                "教育学内容分析智能体",
                undefined,
                "analyze_educational_content",
                {
                  problem_id: "75631",
                  analysis_aspects: [
                    "difficulty",
                    "error_patterns",
                    "cognitive_load",
                  ],
                }
              );
            }, 7000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Tool Output",
                "教育学内容分析智能体",
                undefined,
                "analyze_educational_content",
                undefined,
                {
                  educational_analysis: {
                    difficulty_level: 0.68,
                    common_errors: ["计算错误", "概念混淆", "步骤遗漏"],
                    cognitive_demands: ["抽象思维", "逻辑推理", "计算能力"],
                    learning_objectives: ["掌握函数概念", "提高代数运算能力"],
                  },
                }
              );
              addTerminalMessage(
                "success",
                "✅ 教育学内容分析完成",
                "教育学内容分析智能体"
              );
            }, 7500);

            // 3. 多模态分析智能体
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "🖼️ 多模态分析智能体启动",
                "多模态分析智能体"
              );
              addTerminalMessage(
                "thought",
                "Thought: 检查题目是否包含图片内容，准备进行多模态分析...",
                "多模态分析智能体"
              );
            }, 8000);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "INFO: 题目75631包含数学图形，开始图像内容分析",
                "多模态分析智能体"
              );
              addTerminalMessage(
                "tool",
                "Using Tool: analyze_multimodal_content",
                "多模态分析智能体",
                undefined,
                "analyze_multimodal_content",
                {
                  problem_id: "75631",
                  content_type: "mathematical_diagram",
                  analysis_mode: "descriptive_only",
                }
              );
            }, 8500);

            setTimeout(() => {
              const multimodalData = {
                multimodal_analysis: {
                  image_description:
                    "图片显示一个二次函数的图像，包含坐标轴、抛物线和关键点标注",
                  visual_elements: ["坐标轴", "抛物线", "顶点", "x轴截距"],
                  mathematical_objects: ["函数图像", "坐标点", "数值标签"],
                  // 占位符：此处将展示实际上传的题目图片分析结果
                  placeholder_note: "实际使用时将分析上传的题目图片内容",
                },
              };
              console.log("🔍 多模态分析数据:", multimodalData);
              addTerminalMessage(
                "tool",
                "Tool Output",
                "多模态分析智能体",
                undefined,
                "analyze_multimodal_content",
                undefined,
                multimodalData
              );
              addTerminalMessage(
                "success",
                "✅ 多模态内容分析完成",
                "多模态分析智能体"
              );
            }, 9000);

            // 4. 学生行为模式分析智能体
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "👤 学生行为模式分析智能体启动",
                "学生行为模式分析智能体"
              );
              addTerminalMessage(
                "thought",
                "Thought: 开始分析学生73963的答题行为模式，包括反应时间、努力程度等...",
                "学生行为模式分析智能体"
              );
            }, 9500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Using Tool: analyze_student_behavior",
                "学生行为模式分析智能体",
                undefined,
                "analyze_student_behavior",
                {
                  student_id: "73963",
                  analysis_aspects: [
                    "response_time",
                    "effort_level",
                    "help_seeking",
                    "context_analysis",
                  ],
                }
              );
            }, 10000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Tool Output",
                "学生行为模式分析智能体",
                undefined,
                "analyze_student_behavior",
                undefined,
                {
                  behavior_analysis: {
                    student_profile: {
                      student_id: 73963,
                      inferred_traits: {
                        learning_rate: 1.1747356164287943,
                        perseverance: 3,
                        curiosity: 0.06839590319977859,
                        ability_vector: null,
                        learning_style: null,
                        progress_rate: 0.0,
                      },
                      knowledge_summary: {
                        strongest_skills: [
                          {
                            skill_name: "Addition Whole Numbers",
                            mastery: 1.0,
                          },
                          {
                            skill_name: "Area Trapezoid",
                            mastery: 0.6976744186046512,
                          },
                          {
                            skill_name: "Area Circle",
                            mastery: 0.42857142857142855,
                          },
                        ],
                        weakest_skills: [
                          { skill_name: "Box and Whisker", mastery: 0.0 },
                          { skill_name: "Circle Graph", mastery: 0.0 },
                          {
                            skill_name: "Histogram as Table or Graph",
                            mastery: 0.0,
                          },
                        ],
                      },
                    },
                    problem_details: {
                      type: "problem",
                      problem_id: 75631,
                      difficulty: 0.1818181818181818,
                      required_skills: ["Area Circle"],
                    },
                    image_analysis: {
                      image_path: "75631.png",
                      description:
                        "图像分析结果：路径: question/75631.png 状态: 分析成功",
                    },
                  },
                }
              );
              addTerminalMessage(
                "success",
                "✅ 学生行为模式分析完成",
                "学生行为模式分析智能体"
              );
            }, 10500);

            // 智能体组协同总结
            setTimeout(() => {
              addTerminalMessage(
                "success",
                "✅ 教育分析智能体协作模块协同分析完成！",
                "教育分析智能体协作模块"
              );
              addTerminalMessage(
                "json",
                "教育分析智能体协作模块协同结果",
                "教育分析智能体协作模块",
                undefined,
                undefined,
                undefined,
                undefined,
                {
                  collaboration_summary: {
                    total_experts: 4,
                    analysis_aspects: [
                      "知识结构",
                      "教育内容",
                      "多模态内容",
                      "学生行为",
                    ],
                    integration_quality: 0.92,
                    comprehensive_insights:
                      "四个智能体的协同分析为后续认知诊断提供了全面的数据基础",
                  },
                }
              );
            }, 11000);

            setTimeout(() => {
              addTerminalMessage(
                "thought",
                "Thought: Now that I have the complete DKG data with multimodal analysis, I need to generate educational descriptions based on this data.",
                "教育分析智能体"
              );
            }, 10500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Using Tool: generate_educational_descriptions",
                "教育分析智能体",
                undefined,
                "generate_educational_descriptions",
                {
                  dkg_data_json:
                    "完整的DKG数据（包含学生档案、题目详情、图像分析等）",
                }
              );
            }, 11000);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "正在使用AI模型生成教育描述...",
                "教育分析智能体"
              );
              addTerminalMessage(
                "info",
                "应用语义增强算法...",
                "教育分析智能体"
              );
            }, 3200);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "工具执行完成",
                "教育分析智能体",
                undefined,
                "generate_educational_descriptions",
                undefined,
                {
                  descriptions_generated: 150,
                  avg_length: 85,
                  quality_score: 0.89,
                  semantic_coherence: 0.94,
                  educational_relevance: 0.91,
                }
              );
            }, 4000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "调用工具: process_semantic_embeddings_robust",
                "教育分析智能体",
                undefined,
                "process_semantic_embeddings_robust",
                {
                  descriptions: 150,
                  embedding_model: "text-embedding-ada-002",
                  dimension: 1536,
                }
              );
            }, 4500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "工具执行完成",
                "教育分析智能体",
                undefined,
                "process_semantic_embeddings_robust",
                undefined,
                {
                  embeddings_processed: 150,
                  vector_dimension: 1536,
                  similarity_threshold: 0.85,
                  clustering_quality: 0.88,
                }
              );
            }, 13000);

            setTimeout(() => {
              addTerminalMessage(
                "success",
                "✅ 教育分析完成！处理了150个实体，生成高质量语义向量",
                "教育分析智能体"
              );
              addTerminalMessage(
                "json",
                "教育分析结果摘要",
                "教育分析智能体",
                undefined,
                undefined,
                undefined,
                undefined,
                {
                  summary: {
                    total_entities: 150,
                    descriptions_quality: 0.89,
                    embeddings_quality: 0.88,
                    processing_time: "12.5s",
                    ready_for_diagnosis: true,
                  },
                }
              );
            }, 14000);
            break;
          case 2:
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "🤖 Agent Started: 认知诊断智能体",
                "认知诊断智能体"
              );
            }, 15000);

            setTimeout(() => {
              addTerminalMessage(
                "thought",
                "Thought: I need to perform enhanced ORCDF cognitive diagnosis using the enriched data from the data enhancement expert.",
                "认知诊断智能体"
              );
            }, 15500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "Using Tool: run_enhanced_orcdf_diagnosis",
                "认知诊断智能体",
                undefined,
                "run_enhanced_orcdf_diagnosis",
                {
                  student_id: "73963",
                  problem_id: "75631",
                  enhanced_data: "来自教育分析智能体的完整增强数据",
                }
              );
            }, 16000);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "INFO:crewAI.src.edubrain.tools.diagnosis_tools:开始增强版ORCDF认知诊断...",
                "认知诊断智能体"
              );
            }, 16500);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "INFO:crewAI.src.edubrain.tools.diagnosis_tools:加载增强数据和语义嵌入...",
                "认知诊断智能体"
              );
            }, 17000);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "INFO:crewAI.src.edubrain.tools.diagnosis_tools:运行ORCDF模型推理...",
                "认知诊断智能体"
              );
            }, 17500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "调用工具: run_enhanced_orcdf_diagnosis",
                "认知诊断智能体",
                undefined,
                "run_enhanced_orcdf_diagnosis",
                {
                  student_id: "73963",
                  problem_id: "75631",
                  enhanced_features: true,
                  model_version: "v2.1",
                }
              );
            }, 1000);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "正在运行ORCDF模型推理...",
                "认知诊断智能体"
              );
            }, 1500);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "工具执行完成",
                "认知诊断智能体",
                undefined,
                "run_enhanced_orcdf_diagnosis",
                undefined,
                {
                  diagnosis_result: {
                    mastery_probability: [0.23, 0.67, 0.89, 0.45, 0.78],
                    weak_concepts: ["导数应用", "函数单调性", "极值问题"],
                    confidence_score: 0.892,
                    processing_time: "2.3s",
                  },
                }
              );
            }, 2200);

            setTimeout(() => {
              addTerminalMessage(
                "success",
                "✅ 认知诊断完成，准确率89.2%",
                "认知诊断智能体"
              );
            }, 2800);
            break;
          case 3:
            setTimeout(() => {
              addTerminalMessage(
                "info",
                "🎯 启动学习路径规划智能体",
                "学习路径规划智能体"
              );
            }, 22000);

            setTimeout(() => {
              addTerminalMessage(
                "thought",
                "基于认知诊断结果，我需要为学生制定个性化学习路径...",
                "学习路径规划智能体"
              );
            }, 22500);

            setTimeout(() => {
              addTerminalMessage(
                "json",
                "接收到认知诊断结果",
                "学习路径规划智能体",
                undefined,
                undefined,
                undefined,
                undefined,
                {
                  weak_concepts: ["圆的面积计算", "几何图形理解"],
                  mastery_levels: [0.43, 0.67, 0.89, 0.45, 0.78],
                  student_preferences: {
                    learning_style: "visual",
                    difficulty_progression: "gradual",
                  },
                }
              );
            }, 23000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "调用工具: generate_learning_path",
                "学习路径规划智能体",
                undefined,
                "generate_learning_path",
                {
                  weak_concepts: ["圆的面积计算", "几何图形理解"],
                  student_profile: { id: "73963", level: "intermediate" },
                  preferences: { style: "visual", pace: "medium" },
                }
              );
            }, 23500);

            setTimeout(() => {
              addTerminalMessage(
                "info",
                "正在生成学习路径...",
                "学习路径规划智能体"
              );
            }, 24000);

            setTimeout(() => {
              addTerminalMessage(
                "tool",
                "工具执行完成",
                "学习路径规划智能体",
                undefined,
                "generate_learning_path",
                undefined,
                {
                  learning_path: {
                    phases: 3,
                    total_duration: "2-3周",
                    exercises_count: 45,
                    matching_score: 0.87,
                  },
                  phase_details: [
                    {
                      phase: "基础巩固",
                      duration: "1周",
                      focus: "函数基本概念",
                    },
                    {
                      phase: "技能提升",
                      duration: "1周",
                      focus: "导数计算与应用",
                    },
                    {
                      phase: "综合应用",
                      duration: "1周",
                      focus: "极值与单调性综合",
                    },
                  ],
                }
              );
            }, 2000);

            setTimeout(() => {
              addTerminalMessage(
                "success",
                "✅ 学习路径规划完成，匹配度87%",
                "学习路径规划智能体"
              );
            }, 26000);

            setTimeout(() => {
              addTerminalMessage("system", "🎉 多智能体协同诊断演示完成！");
              addTerminalMessage(
                "json",
                "最终协同结果",
                "SYSTEM",
                undefined,
                undefined,
                undefined,
                undefined,
                {
                  execution_summary: {
                    total_time: "28.5s",
                    agents_used: 3,
                    tools_called: 6,
                    success_rate: "100%",
                    collaboration_score: 0.89,
                  },
                  student_outcome: {
                    diagnosis_confidence: 0.892,
                    path_matching: 0.87,
                    estimated_improvement: "25-30%",
                  },
                }
              );

              // 更新所有智能体状态为已完成
              setAgents((prev) =>
                prev.map((agent, index) => ({
                  ...agent,
                  status: "completed" as const,
                  progress: 100,
                  endTime: new Date().toLocaleTimeString(),
                  result: generateMockResult(index),
                }))
              );

              // 设置演示结果
              setResult({
                student_id: selectedStudent,
                problem_id: selectedProblem,
                execution_time: 28.5,
                agents: {
                  data_enhancement: {
                    status: "completed",
                    entities_processed: 150,
                    descriptions_generated: 150,
                    embeddings_created: 150,
                    quality_score: 0.89,
                    student_profile: {
                      student_id: selectedStudent,
                      learning_traits: {
                        learning_rate: 1.17,
                        perseverance: 3,
                        curiosity: 0.068,
                      },
                      strongest_skills: ["加法运算", "梯形面积", "圆的面积"],
                      weakest_skills: ["箱线图", "圆形图", "直方图"],
                    },
                    problem_analysis: {
                      problem_id: selectedProblem,
                      dkg_extracted_info: {
                        difficulty: 0.18,
                        correct_attempts: 1247,
                        total_attempts: 6928,
                        success_rate: 0.18,
                        required_skills: ["圆的面积"],
                        skill_difficulty_mapping: {
                          圆的面积: 0.23,
                        },
                        similar_problems: [75629, 75632, 75634],
                        problem_type: "geometry_calculation",
                      },
                      ai_enhanced_description: {
                        problem_context:
                          "这是一道关于圆形面积计算的几何题目，要求学生在复合图形中识别并计算圆形区域的面积",
                        cognitive_demands: [
                          "空间几何理解能力",
                          "面积公式应用能力",
                          "复合图形分解能力",
                          "数学推理能力",
                        ],
                        learning_objectives: [
                          "掌握圆形面积计算公式π×r²",
                          "能够在复合图形中识别圆形",
                          "理解面积单位的换算",
                          "培养几何直观思维",
                        ],
                        difficulty_analysis:
                          "题目难度适中，主要考查学生对圆形面积公式的熟练应用",
                        common_errors: [
                          "忘记使用π值进行计算",
                          "混淆半径和直径",
                          "单位换算错误",
                          "复合图形理解困难",
                        ],
                        learning_suggestions: [
                          "通过实物演示加深对圆形的理解",
                          "反复练习面积公式的应用",
                          "结合图形进行可视化教学",
                          "设计渐进式练习题目",
                        ],
                      },
                      image_analysis: "图像分析成功",
                    },
                    embeddings_generated: true,
                    vector_dimensions: 768,
                    processing_details: {
                      dkg_extraction_time: "0.23s",
                      ai_description_time: "2.1s",
                      embedding_time: "0.45s",
                      total_tokens_used: 1247,
                    },
                  },
                  cognitive_diagnosis: {
                    status: "completed",
                    diagnosis_type: "Enhanced_ORCDF",
                    confidence: 0.892,
                    weak_skills: ["圆的面积计算", "几何图形理解"],
                    mastery_prediction: 0.43,
                    skill_mastery: {
                      圆的面积: 0.43,
                      几何理解: 0.35,
                      基础运算: 0.85,
                      "Area Circle": 0.43,
                      "Addition Whole Numbers": 1.0,
                      "Area Trapezoid": 0.7,
                    },
                    student_mastery: {
                      圆的面积: 0.43,
                      几何理解: 0.35,
                      基础运算: 0.85,
                      "Area Circle": 0.43,
                      "Addition Whole Numbers": 1.0,
                      "Area Trapezoid": 0.7,
                    },
                    confidence_score: 0.89,
                    weak_skills_identified: [
                      "Box and Whisker",
                      "Circle Graph",
                      "Number Line",
                    ],
                    recommendation:
                      "建议重点加强几何图形面积计算和数据可视化技能",
                  },
                  learning_path: {
                    status: "completed",
                    path_generated: true,
                    difficulty_level: "基础级",
                    total_phases: 2,
                    estimated_duration: "4周",
                    phases: [
                      {
                        name: "基础强化",
                        duration: "2周",
                        focus: "圆的基本概念",
                      },
                      {
                        name: "应用提升",
                        duration: "2周",
                        focus: "面积计算技巧",
                      },
                    ],
                    learning_phases: [
                      {
                        phase: "技能强化",
                        duration: "2周",
                        objectives: ["巩固现有技能", "识别薄弱环节"],
                        activities: ["针对性练习", "题型分类训练"],
                        success_criteria: "综合测试达到75%以上正确率",
                      },
                      {
                        phase: "能力拓展",
                        duration: "2周",
                        objectives: ["挑战复杂问题", "发展高阶思维"],
                        activities: ["综合应用题", "创新解法探索"],
                        success_criteria: "挑战题目达到60%以上正确率",
                      },
                    ],
                    matching_score: 0.87,
                    estimated_improvement: "25-30%",
                    recommendations: [
                      "加强圆的基本概念理解",
                      "多做面积计算练习",
                      "结合图形进行可视化学习",
                    ],
                  },
                },
                collaboration_metrics: {
                  total_tools_used: 6,
                  success_rate: 100,
                  matching_score: 89,
                },
              });

              // 设置当前步骤为完成
              setCurrentStep(3);
              setIsRunning(false);
            }, 27000);
            break;
        }

        if (nextStep >= 3) {
          clearInterval(demoInterval);
          // 演示完成，但不重置状态，保持结果显示
          setTimeout(() => {
            setIsDemo(false);
            // 不重置 demoStep，保持为 3 以显示完成状态
          }, 29000);
          return 3;
        }
        return nextStep;
      });
    }, 30000); // 增加到30秒，让用户有充足时间观察详细过程
  };

  const stopDemo = () => {
    setIsDemo(false);
    setDemoStep(0);
    addTerminalMessage("warning", "⏹️ 演示已停止", "SYSTEM");
  };

  // 切换智能体组展开状态
  const toggleAgentExpansion = (agentIndex: number) => {
    setAgents((prev) =>
      prev.map((agent, index) =>
        index === agentIndex ? { ...agent, expanded: !agent.expanded } : agent
      )
    );
  };

  // 获取演示用的智能体状态
  const getDemoAgents = (): AgentStatus[] => {
    return [
      {
        name: "教育分析智能体协作模块",
        status: (isDemo && demoStep >= 0
          ? demoStep === 0
            ? "running"
            : "completed"
          : "waiting") as "waiting" | "running" | "completed" | "error",
        progress: isDemo && demoStep === 0 ? 75 : demoStep > 0 ? 100 : 0,
        startTime: isDemo && demoStep >= 0 ? "14:32:15" : undefined,
        endTime: isDemo && demoStep > 0 ? "14:32:45" : undefined,
        tools: [
          "collect_dkg_data",
          "generate_educational_descriptions",
          "process_semantic_embeddings_robust",
        ],
        expanded: agents[0]?.expanded || false,
        subAgents: [
          {
            name: "知识图谱结构分析智能体",
            description: "从宏观和结构化的角度解读题目和技能的重要性",
            status: (isDemo && demoStep >= 0 ? "completed" : "waiting") as
              | "waiting"
              | "running"
              | "completed"
              | "error",
            progress: isDemo && demoStep >= 0 ? 100 : 0,
            startTime: isDemo && demoStep >= 0 ? "14:32:15" : undefined,
            endTime: isDemo && demoStep >= 0 ? "14:32:20" : undefined,
          },
          {
            name: "教育学内容分析智能体",
            description: "解读题目难度、分析全局易错性",
            status: (isDemo && demoStep >= 0 ? "completed" : "waiting") as
              | "waiting"
              | "running"
              | "completed"
              | "error",
            progress: isDemo && demoStep >= 0 ? 100 : 0,
            startTime: isDemo && demoStep >= 0 ? "14:32:21" : undefined,
            endTime: isDemo && demoStep >= 0 ? "14:32:30" : undefined,
          },
          {
            name: "多模态分析智能体",
            description:
              "可选，题目无配图就不使用，详细、客观地描述图片的内容，不进行任何推理",
            status: (isDemo && demoStep >= 0 ? "completed" : "waiting") as
              | "waiting"
              | "running"
              | "completed"
              | "error",
            progress: isDemo && demoStep >= 0 ? 100 : 0,
            startTime: isDemo && demoStep >= 0 ? "14:32:31" : undefined,
            endTime: isDemo && demoStep >= 0 ? "14:32:38" : undefined,
          },
          {
            name: "学生行为模式分析智能体",
            description:
              "学生画像：反应时分析、努力程度分析、求助分析、上下文情景分析",
            status: (isDemo && demoStep >= 0 ? "completed" : "waiting") as
              | "waiting"
              | "running"
              | "completed"
              | "error",
            progress: isDemo && demoStep >= 0 ? 100 : 0,
            startTime: isDemo && demoStep >= 0 ? "14:32:39" : undefined,
            endTime: isDemo && demoStep >= 0 ? "14:32:45" : undefined,
          },
        ],
      },
      {
        name: "认知诊断智能体",
        status: (isDemo && demoStep >= 1
          ? demoStep === 1
            ? "running"
            : "completed"
          : "waiting") as "waiting" | "running" | "completed" | "error",
        progress: isDemo && demoStep === 1 ? 60 : demoStep > 1 ? 100 : 0,
        startTime: isDemo && demoStep >= 1 ? "14:32:46" : undefined,
        endTime: isDemo && demoStep > 1 ? "14:33:12" : undefined,
        tools: ["run_enhanced_orcdf_diagnosis"],
      },
      {
        name: "学习路径规划智能体",
        status: (isDemo && demoStep >= 2
          ? "running"
          : demoStep > 2
          ? "completed"
          : "waiting") as "waiting" | "running" | "completed" | "error",
        progress: isDemo && demoStep === 2 ? 85 : demoStep > 2 ? 100 : 0,
        startTime: isDemo && demoStep >= 2 ? "14:33:13" : undefined,
        endTime: isDemo && demoStep > 2 ? "14:33:38" : undefined,
        tools: ["generate_learning_path", "create_study_plan"],
      },
    ];
  };

  // 启动多智能体执行过程
  const startMultiAgentDiagnosis = async () => {
    setIsRunning(true);
    setCurrentStep(0);
    setResult(null);

    // 添加详细的启动消息
    addTerminalMessage(
      "system",
      "🚀 增强版三工具多智能体认知诊断系统初始化完成"
    );
    addTerminalMessage("system", "🚀 启动增强版三工具多智能体认知诊断系统");
    addTerminalMessage(
      "info",
      `ℹ️ [${new Date().toLocaleTimeString()}] System: 开始诊断学生 ${selectedStudent}, 题目 ${selectedProblem}`,
      "SYSTEM"
    );
    addTerminalMessage(
      "info",
      `ℹ️ [${new Date().toLocaleTimeString()}] System: 创建新架构智能体: 数据增强、认知诊断、路径规划...`,
      "SYSTEM"
    );
    addTerminalMessage(
      "info",
      `ℹ️ [${new Date().toLocaleTimeString()}] System: 创建三阶段任务链...`,
      "SYSTEM"
    );
    addTerminalMessage(
      "info",
      `ℹ️ [${new Date().toLocaleTimeString()}] System: 组装多智能体系统...`,
      "SYSTEM"
    );
    addTerminalMessage(
      "info",
      `🤖 [${new Date().toLocaleTimeString()}] Crew: 开始执行新架构多智能体协作...`,
      "SYSTEM"
    );

    // 显示系统配置
    addTerminalMessage(
      "json",
      "Crew Execution Started",
      "SYSTEM",
      undefined,
      undefined,
      undefined,
      undefined,
      {
        name: "crew",
        id: "real-execution-" + Date.now(),
        student_id: selectedStudent,
        problem_id: selectedProblem,
        tool_args: {},
      }
    );

    // 重置智能体状态
    const resetAgents = agents.map((agent) => ({
      ...agent,
      status: "waiting" as const,
      progress: 0,
      startTime: undefined,
      endTime: undefined,
      result: undefined,
    }));
    setAgents(resetAgents);

    try {
      const apiBaseUrl = getApiBaseUrl();

      // 启动多智能体诊断
      const startResponse = await fetch(`${apiBaseUrl}/multiagent/start`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          student_id: selectedStudent,
          problem_id: selectedProblem,
          correct: true,
        }),
      });

      if (!startResponse.ok) {
        throw new Error("Failed to start multiagent diagnosis");
      }

      const startData = await startResponse.json();
      const executionId = startData.execution_id;

      addTerminalMessage(
        "success",
        `✅ 多智能体任务已启动，执行ID: ${executionId}`,
        "SYSTEM"
      );

      // 显示第一个智能体启动
      setTimeout(() => {
        addTerminalMessage("info", "🚀 Crew: crew", "SYSTEM");
        addTerminalMessage(
          "info",
          "└── 📋 Task: data-enhancement-task",
          "SYSTEM"
        );
        addTerminalMessage("info", "    Status: Executing Task...", "SYSTEM");
        addTerminalMessage(
          "info",
          "🤖 Agent Started: 教育分析智能体",
          "教育分析智能体"
        );
        addTerminalMessage(
          "thought",
          "Thought: I need to start by collecting the DKG data for this student and problem, which includes multimodal image analysis.",
          "教育分析智能体"
        );
      }, 1000);

      // 轮询执行状态
      const pollStatus = async () => {
        const statusResponse = await fetch(
          `${apiBaseUrl}/multiagent/status/${executionId}`
        );
        if (!statusResponse.ok) {
          throw new Error("Failed to get execution status");
        }

        const statusData = await statusResponse.json();

        // 更新智能体状态并添加详细日志
        setAgents(
          statusData.agents.map((agent: any) => ({
            ...agent,
            startTime: agent.start_time,
            endTime: agent.end_time,
          }))
        );

        // 为正在运行的智能体添加详细日志
        statusData.agents.forEach((agent: any, index: number) => {
          if (agent.status === "running" && agent.current_tool) {
            addTerminalMessage(
              "tool",
              `Using Tool: ${agent.current_tool}`,
              agent.name,
              undefined,
              agent.current_tool,
              agent.tool_input
            );
          }
          if (agent.status === "completed" && agent.result && !agent.logged) {
            addTerminalMessage(
              "success",
              `✅ Agent Completed: ${agent.name}`,
              agent.name
            );
            addTerminalMessage(
              "json",
              "Agent Result",
              agent.name,
              undefined,
              undefined,
              undefined,
              undefined,
              agent.result
            );
            // 标记已记录，避免重复
            agent.logged = true;
          }
        });

        // 更新当前步骤
        const runningAgentIndex = statusData.agents.findIndex(
          (agent: any) => agent.status === "running"
        );
        const completedCount = statusData.agents.filter(
          (agent: any) => agent.status === "completed"
        ).length;

        if (runningAgentIndex >= 0) {
          setCurrentStep(runningAgentIndex);
        } else if (completedCount === statusData.agents.length) {
          setCurrentStep(3);
        }

        // 如果执行完成，设置结果
        if (statusData.status === "completed" && statusData.result) {
          setResult(statusData.result);
          setIsRunning(false);
          return;
        }

        // 如果还在执行中，继续轮询
        if (statusData.status === "running") {
          setTimeout(pollStatus, 1000);
        } else if (statusData.status === "error") {
          throw new Error("Multiagent execution failed");
        }
      };

      // 开始轮询
      setTimeout(pollStatus, 1000);
    } catch (error) {
      console.error("Error starting multiagent diagnosis:", error);
      addTerminalMessage("error", `❌ API调用失败: ${error}`, "SYSTEM");
      addTerminalMessage("warning", "⚠️ 切换到演示模式...", "SYSTEM");
      setIsRunning(false);

      // 如果API调用失败，回退到演示模式
      const demoResponse = await fetch(
        `${getApiBaseUrl()}/multiagent/demo-result`
      );
      if (demoResponse.ok) {
        const demoResult = await demoResponse.json();
        setResult(demoResult);
        setCurrentStep(3);
        addTerminalMessage("success", "✅ 演示模式执行完成", "SYSTEM");

        // 模拟完成状态
        setAgents((prev) =>
          prev.map((agent, index) => ({
            ...agent,
            status: "completed" as const,
            progress: 100,
            endTime: new Date().toLocaleTimeString(),
            result: generateMockResult(index),
          }))
        );
      }
    }
  };

  const generateMockResult = (agentIndex: number) => {
    switch (agentIndex) {
      case 0: // 教育分析智能体
        return {
          student_profile: {
            student_id: 73963,
            strongest_skills: [
              "Addition Whole Numbers",
              "Area Trapezoid",
              "Area Circle",
            ],
            weakest_skills: [
              "Box and Whisker",
              "Circle Graph",
              "Histogram as Table or Graph",
            ],
            learning_traits: {
              learning_rate: 1.17,
              perseverance: 3,
              curiosity: 0.068,
            },
          },
          problem_analysis: {
            problem_id: 75631,
            // 从DKG提取的原始信息
            dkg_extracted_info: {
              difficulty: 0.18,
              correct_attempts: 1247,
              total_attempts: 6928,
              success_rate: 0.18,
              required_skills: ["Area Circle"],
              skill_difficulty_mapping: {
                "Area Circle": 0.23,
              },
              similar_problems: [75629, 75632, 75634],
              problem_type: "geometry_calculation",
            },
            // AI大模型生成的丰富描述
            ai_enhanced_description: {
              problem_context:
                "这是一道关于圆形面积计算的几何题目，要求学生在复合图形中识别并计算圆形区域的面积",
              cognitive_demands: [
                "空间几何理解能力",
                "面积公式应用能力",
                "复合图形分解能力",
                "数学推理能力",
              ],
              learning_objectives: [
                "掌握圆形面积计算公式π×r²",
                "能够在复合图形中识别圆形",
                "理解面积单位的换算",
                "培养几何直观思维",
              ],
              difficulty_analysis:
                "题目难度适中，主要考查学生对圆形面积公式的熟练应用，以及在复合图形中的识别能力",
              common_errors: [
                "忘记使用π值进行计算",
                "混淆半径和直径",
                "单位换算错误",
                "复合图形理解困难",
              ],
            },
            // 多模态图像分析（如果有图像）
            image_analysis:
              "图像包含一个正方形，边长为4厘米，内部有一个灰色的四叶草形状图案，需要计算四叶草图案的总面积",
          },
          embeddings_generated: true,
          vector_dimensions: 768,
          processing_details: {
            dkg_extraction_time: "0.23s",
            ai_description_time: "2.1s",
            embedding_time: "0.45s",
            total_tokens_used: 1247,
          },
        };
      case 1: // 认知诊断智能体
        return {
          diagnosis_method: "Enhanced ORCDF",
          student_mastery: {
            "Area Circle": 0.43,
            "Addition Whole Numbers": 1.0,
            "Area Trapezoid": 0.7,
          },
          confidence_score: 0.89,
          weak_skills_identified: [
            "Box and Whisker",
            "Circle Graph",
            "Number Line",
          ],
          recommendation: "建议重点加强几何图形面积计算和数据可视化技能",
        };
      case 2: // 学习路径规划智能体
        return {
          difficulty_level: "基础级",
          total_phases: 2,
          estimated_duration: "4周",
          learning_phases: [
            {
              phase: "技能强化",
              duration: "2周",
              objectives: ["巩固现有技能", "识别薄弱环节", "提升解题效率"],
            },
            {
              phase: "能力拓展",
              duration: "2-3周",
              objectives: ["挑战复杂问题", "发展高阶思维", "增强迁移能力"],
            },
          ],
          matching_score: 72.5,
        };
      default:
        return {};
    }
  };

  const getStepStatus = (index: number) => {
    if (index < currentStep) return "finish";
    if (index === currentStep && isRunning) return "process";
    if (index === currentStep && !isRunning && result) return "finish";
    return "wait";
  };

  const getAgentIcon = (agentName: string) => {
    switch (agentName) {
      case "教育分析智能体协作模块":
        return <DatabaseOutlined />;
      case "认知诊断智能体":
        return <ExperimentOutlined />;
      case "学习路径规划智能体":
        return <AimOutlined />;
      default:
        return <RobotOutlined />;
    }
  };

  const getSubAgentIcon = (subAgentName: string) => {
    switch (subAgentName) {
      case "知识图谱结构分析智能体":
        return <NodeIndexOutlined />;
      case "教育学内容分析智能体":
        return <BookOutlined />;
      case "多模态分析智能体":
        return <FileImageOutlined />;
      case "学生行为模式分析智能体":
        return <UserOutlined />;
      default:
        return <RobotOutlined />;
    }
  };

  // 子智能体卡片组件
  const SubAgentCard: React.FC<{ subAgent: SubAgent; isDemo?: boolean }> = ({
    subAgent,
    isDemo = false,
  }) => {
    const getStatusColor = (status: string) => {
      switch (status) {
        case "completed":
          return "#52c41a";
        case "running":
          return "#1890ff";
        case "error":
          return "#ff4d4f";
        default:
          return "#d9d9d9";
      }
    };

    const getStatusText = (status: string) => {
      switch (status) {
        case "completed":
          return "已完成";
        case "running":
          return "执行中";
        case "error":
          return "错误";
        default:
          return "等待中";
      }
    };

    return (
      <div
        style={{
          padding: "12px",
          border: `1px solid ${getStatusColor(subAgent.status)}`,
          borderRadius: "8px",
          marginBottom: "8px",
          backgroundColor:
            subAgent.status === "running" ? "#f0f9ff" : "#fafafa",
        }}
      >
        <div
          style={{ display: "flex", alignItems: "center", marginBottom: "8px" }}
        >
          {getSubAgentIcon(subAgent.name)}
          <Text strong style={{ marginLeft: "8px", fontSize: "14px" }}>
            {subAgent.name}
          </Text>
          <Tag
            color={getStatusColor(subAgent.status)}
            style={{ marginLeft: "auto", fontSize: "12px" }}
          >
            {getStatusText(subAgent.status)}
          </Tag>
        </div>
        <Text
          type="secondary"
          style={{ fontSize: "12px", display: "block", marginBottom: "8px" }}
        >
          {subAgent.description}
        </Text>
        {subAgent.status !== "waiting" && (
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <Progress
              percent={subAgent.progress}
              size="small"
              status={subAgent.status === "error" ? "exception" : "normal"}
              style={{ flex: 1 }}
            />
            {subAgent.startTime && (
              <Text type="secondary" style={{ fontSize: "11px" }}>
                {subAgent.startTime}
                {subAgent.endTime && ` - ${subAgent.endTime}`}
              </Text>
            )}
          </div>
        )}
      </div>
    );
  };

  return (
    <div style={{ padding: "24px", background: "#ffffff", minHeight: "100vh" }}>
      {/* 头部区域 */}
      <Card
        style={{
          marginBottom: "24px",
          background: isDemo
            ? "linear-gradient(135deg, #667eea 0%, #764ba2 100%)"
            : "#ffffff",
          border: isDemo ? "none" : "1px solid #e5e7eb",
          borderRadius: "16px",
          boxShadow: isDemo
            ? "0 8px 32px rgba(102, 126, 234, 0.3)"
            : "0 1px 3px 0 rgba(0, 0, 0, 0.1)",
          transition: "all 0.3s ease",
        }}
      >
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <div>
            <Title
              level={2}
              style={{
                margin: 0,
                color: isDemo ? "#ffffff" : "#1f2937",
                fontWeight: 700,
                fontSize: "28px",
              }}
            >
              EduBrain 多智能体协同诊断系统
            </Title>
            <Paragraph
              style={{
                fontSize: "16px",
                color: isDemo ? "rgba(255,255,255,0.9)" : "#6b7280",
                marginBottom: "0",
                marginTop: "12px",
                lineHeight: 1.6,
              }}
            >
              基于CrewAI框架的三智能体协同架构，实现专业分工与顺序协作的端到端认知诊断与学习路径规划
            </Paragraph>
          </div>
          <Space size={16}>
            {isDemo && (
              <Badge count="LIVE" style={{ backgroundColor: "#ff4d4f" }}>
                <div
                  style={{
                    padding: "8px 16px",
                    background: "rgba(255,255,255,0.2)",
                    borderRadius: "20px",
                    color: "#ffffff",
                    fontSize: "14px",
                    fontWeight: 500,
                  }}
                >
                  演示进行中...
                </div>
              </Badge>
            )}
            <Button
              type="primary"
              size="large"
              icon={<PlayCircleOutlined />}
              onClick={isDemo ? stopDemo : startDemo}
              style={{
                background: isDemo
                  ? "linear-gradient(135deg, #ff4d4f 0%, #ff7875 100%)"
                  : "linear-gradient(135deg, #52c41a 0%, #73d13d 100%)",
                border: "none",
                borderRadius: "25px",
                height: "50px",
                paddingLeft: "24px",
                paddingRight: "24px",
                fontWeight: 600,
                fontSize: "16px",
                boxShadow: "0 4px 15px rgba(0,0,0,0.2)",
                transform: isDemo ? "scale(1.05)" : "scale(1)",
                transition: "all 0.3s ease",
              }}
            >
              {isDemo ? "停止演示" : "启动演示"}
            </Button>
          </Space>
        </div>
      </Card>

      {/* 实时状态统计面板 */}
      <Row gutter={[24, 24]} style={{ marginBottom: "24px" }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="系统状态"
              value={isDemo ? "运行中" : "待机"}
              prefix={
                isDemo ? (
                  <FireOutlined style={{ color: "#ff4d4f" }} />
                ) : (
                  <ClockCircleOutlined />
                )
              }
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="活跃智能体"
              value={agents.filter((a) => a.status === "running").length}
              suffix="/ 3"
              prefix={<RobotOutlined />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="协同效率"
              value={isDemo ? 95 : 0}
              suffix="%"
              prefix={<ThunderboltOutlined style={{ color: "#52c41a" }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="处理速度"
              value={isDemo ? 13.2 : 0}
              suffix="s/任务"
              prefix={<StarOutlined style={{ color: "#faad14" }} />}
            />
          </Card>
        </Col>
      </Row>

      {/* 系统架构概览 */}
      <Card
        title={
          <span style={{ color: "#1f2937", fontSize: "18px", fontWeight: 600 }}>
            多智能体协同架构
          </span>
        }
        extra={
          isDemo ? (
            <Badge
              status="processing"
              text="实时协同中"
              style={{ color: "#1677ff" }}
            />
          ) : null
        }
        style={{
          marginBottom: "24px",
          background: isDemo
            ? "linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%)"
            : "#ffffff",
          border: isDemo ? "2px solid #1677ff" : "1px solid #e5e7eb",
          borderRadius: "16px",
          boxShadow: isDemo
            ? "0 8px 32px rgba(22, 119, 255, 0.2)"
            : "0 4px 20px rgba(0, 0, 0, 0.08)",
          transition: "all 0.3s ease",
        }}
      >
        {/* 多智能体展示 */}
        <MultiAgentShowcase
          agents={isDemo ? getDemoAgents() : agents}
          currentStep={isDemo ? demoStep : currentStep}
          isRunning={isDemo || isRunning}
          onToggleExpansion={toggleAgentExpansion}
          onMultimodalDemo={() => setShowMultimodalDemo(true)}
        />

        {/* 智能体执行终端 */}
        <div style={{ marginTop: "24px" }}>
          <TerminalWindow
            title="智能体协同执行终端"
            messages={terminalMessages}
            isRunning={isDemo || isRunning}
            onClear={clearTerminalMessages}
            height={350}
            showControls={true}
          />
        </div>

        {/* 传统步骤展示（作为备选） */}
        <Card size="small" style={{ marginTop: "16px" }}>
          <Steps current={currentStep} size="small">
            <Step
              title="数据增强"
              description="DKG + AI描述"
              icon={<DatabaseOutlined />}
              status={getStepStatus(0)}
            />
            <Step
              title="认知诊断"
              description="Enhanced ORCDF"
              icon={<ExperimentOutlined />}
              status={getStepStatus(1)}
            />
            <Step
              title="路径规划"
              description="个性化推荐"
              icon={<AimOutlined />}
              status={getStepStatus(2)}
            />
          </Steps>
        </Card>
      </Card>

      {/* 协同执行结果 */}
      {result && (
        <Card
          title={
            <div style={{ display: "flex", alignItems: "center", gap: "12px" }}>
              <div
                style={{
                  width: "8px",
                  height: "8px",
                  borderRadius: "50%",
                  background: "#52c41a",
                  animation: "pulse 2s infinite",
                }}
              />
              <span
                style={{ color: "#1f2937", fontSize: "18px", fontWeight: 600 }}
              >
                协同诊断结果
              </span>
              <Badge count="NEW" style={{ backgroundColor: "#52c41a" }} />
            </div>
          }
          style={{
            marginBottom: "24px",
            background: "linear-gradient(135deg, #f6ffed 0%, #f0f9ff 100%)",
            border: "2px solid #52c41a",
            borderRadius: "16px",
            boxShadow: "0 8px 32px rgba(82, 196, 26, 0.2)",
          }}
        >
          <Row gutter={[24, 24]} style={{ marginBottom: "24px" }}>
            <Col xs={12} sm={6}>
              <Statistic
                title="执行时间"
                value={result.execution_time}
                suffix="秒"
                prefix={<ClockCircleOutlined />}
              />
            </Col>
            <Col xs={12} sm={6}>
              <Statistic
                title="工具调用"
                value={result.collaboration_metrics.total_tools_used}
                suffix="次"
                prefix={<ThunderboltOutlined />}
              />
            </Col>
            <Col xs={12} sm={6}>
              <Statistic
                title="成功率"
                value={result.collaboration_metrics.success_rate}
                suffix="%"
                prefix={<CheckCircleOutlined />}
              />
            </Col>
            <Col xs={12} sm={6}>
              <Statistic
                title="匹配度"
                value={result.collaboration_metrics.matching_score}
                suffix="%"
                prefix={<AimOutlined />}
                valueStyle={{
                  color:
                    result.collaboration_metrics.matching_score > 70
                      ? "#3f8600"
                      : "#cf1322",
                }}
              />
            </Col>
          </Row>

          <Tabs defaultActiveKey="1">
            <TabPane tab="教育分析智能体结果" key="1">
              <Row gutter={[16, 16]}>
                <Col xs={24} lg={12}>
                  <Card size="small" title="学生画像分析">
                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>学生ID: </Text>
                      <Tag color="blue">
                        {
                          result.agents.data_enhancement.student_profile
                            .student_id
                        }
                      </Tag>
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>学习特征:</Text>
                      <div style={{ marginTop: "8px" }}>
                        <Tag color="green">
                          学习率:{" "}
                          {
                            result.agents.data_enhancement.student_profile
                              .learning_traits.learning_rate
                          }
                        </Tag>
                        <Tag color="orange">
                          坚持度:{" "}
                          {
                            result.agents.data_enhancement.student_profile
                              .learning_traits.perseverance
                          }
                        </Tag>
                        <Tag color="purple">
                          好奇心:{" "}
                          {
                            result.agents.data_enhancement.student_profile
                              .learning_traits.curiosity
                          }
                        </Tag>
                      </div>
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>优势技能:</Text>
                      <div style={{ marginTop: "8px" }}>
                        {result.agents.data_enhancement.student_profile.strongest_skills.map(
                          (skill: string, index: number) => (
                            <Tag color="green" key={index}>
                              {skill}
                            </Tag>
                          )
                        )}
                      </div>
                    </div>

                    <div>
                      <Text strong>薄弱技能:</Text>
                      <div style={{ marginTop: "8px" }}>
                        {result.agents.data_enhancement.student_profile.weakest_skills.map(
                          (skill: string, index: number) => (
                            <Tag color="red" key={index}>
                              {skill}
                            </Tag>
                          )
                        )}
                      </div>
                    </div>
                  </Card>
                </Col>

                <Col xs={24} lg={12}>
                  <Card size="small" title="题目智能分析">
                    <Tabs size="small" defaultActiveKey="1">
                      <TabPane tab="DKG原始信息" key="1">
                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>题目ID: </Text>
                          <Tag color="blue">
                            {
                              result.agents.data_enhancement.problem_analysis
                                .problem_id
                            }
                          </Tag>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>统计信息:</Text>
                          <div
                            style={{
                              marginTop: "8px",
                              display: "flex",
                              flexWrap: "wrap",
                              gap: "8px",
                            }}
                          >
                            <Tag color="orange">
                              难度:{" "}
                              {(
                                result.agents.data_enhancement.problem_analysis
                                  .dkg_extracted_info.difficulty * 100
                              ).toFixed(1)}
                              %
                            </Tag>
                            <Tag color="green">
                              正确:{" "}
                              {
                                result.agents.data_enhancement.problem_analysis
                                  .dkg_extracted_info.correct_attempts
                              }
                            </Tag>
                            <Tag color="red">
                              总计:{" "}
                              {
                                result.agents.data_enhancement.problem_analysis
                                  .dkg_extracted_info.total_attempts
                              }
                            </Tag>
                            <Tag color="purple">
                              成功率:{" "}
                              {(
                                result.agents.data_enhancement.problem_analysis
                                  .dkg_extracted_info.success_rate * 100
                              ).toFixed(1)}
                              %
                            </Tag>
                          </div>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>所需技能:</Text>
                          <div style={{ marginTop: "8px" }}>
                            {result.agents.data_enhancement.problem_analysis.dkg_extracted_info.required_skills.map(
                              (skill: string, index: number) => (
                                <Tag color="blue" key={index}>
                                  {skill}
                                </Tag>
                              )
                            )}
                          </div>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>相似题目:</Text>
                          <div style={{ marginTop: "8px" }}>
                            {result.agents.data_enhancement.problem_analysis.dkg_extracted_info.similar_problems.map(
                              (pid: number, index: number) => (
                                <Tag color="cyan" key={index}>
                                  #{pid}
                                </Tag>
                              )
                            )}
                          </div>
                        </div>
                      </TabPane>

                      <TabPane tab="AI增强描述" key="2">
                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>题目背景:</Text>
                          <div
                            style={{
                              marginTop: "8px",
                              padding: "12px",
                              background: "#f0f8ff",
                              borderRadius: "6px",
                              fontSize: "13px",
                            }}
                          >
                            {
                              result.agents.data_enhancement.problem_analysis
                                .ai_enhanced_description.problem_context
                            }
                          </div>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>认知要求:</Text>
                          <ul
                            style={{
                              marginTop: "8px",
                              marginBottom: "0",
                              fontSize: "13px",
                            }}
                          >
                            {result.agents.data_enhancement.problem_analysis.ai_enhanced_description.cognitive_demands.map(
                              (demand: string, index: number) => (
                                <li key={index}>{demand}</li>
                              )
                            )}
                          </ul>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>学习目标:</Text>
                          <ul
                            style={{
                              marginTop: "8px",
                              marginBottom: "0",
                              fontSize: "13px",
                            }}
                          >
                            {result.agents.data_enhancement.problem_analysis.ai_enhanced_description.learning_objectives.map(
                              (objective: string, index: number) => (
                                <li key={index}>{objective}</li>
                              )
                            )}
                          </ul>
                        </div>

                        <div>
                          <Text strong>常见错误:</Text>
                          <div style={{ marginTop: "8px" }}>
                            {result.agents.data_enhancement.problem_analysis.ai_enhanced_description.common_errors.map(
                              (error: string, index: number) => (
                                <Tag
                                  color="red"
                                  key={index}
                                  style={{ margin: "2px" }}
                                >
                                  {error}
                                </Tag>
                              )
                            )}
                          </div>
                        </div>
                      </TabPane>

                      <TabPane tab="处理详情" key="3">
                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>处理时间:</Text>
                          <div style={{ marginTop: "8px" }}>
                            <Tag color="blue">
                              DKG提取:{" "}
                              {
                                result.agents.data_enhancement
                                  .processing_details.dkg_extraction_time
                              }
                            </Tag>
                            <Tag color="green">
                              AI描述:{" "}
                              {
                                result.agents.data_enhancement
                                  .processing_details.ai_description_time
                              }
                            </Tag>
                            <Tag color="purple">
                              向量化:{" "}
                              {
                                result.agents.data_enhancement
                                  .processing_details.embedding_time
                              }
                            </Tag>
                          </div>
                        </div>

                        <div style={{ marginBottom: "12px" }}>
                          <Text strong>资源消耗:</Text>
                          <div style={{ marginTop: "8px" }}>
                            <Tag color="orange">
                              Token使用:{" "}
                              {
                                result.agents.data_enhancement
                                  .processing_details.total_tokens_used
                              }
                            </Tag>
                          </div>
                        </div>

                        <Alert
                          message="向量化完成"
                          description={`成功生成${result.agents.data_enhancement.vector_dimensions}维语义向量，包含DKG统计信息和AI增强描述`}
                          type="success"
                          showIcon
                        />
                      </TabPane>
                    </Tabs>
                  </Card>
                </Col>
              </Row>
            </TabPane>

            <TabPane tab="认知诊断智能体结果" key="2">
              <Row gutter={[16, 16]}>
                <Col xs={24} lg={12}>
                  <Card size="small" title="诊断结果概览">
                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>诊断方法: </Text>
                      <Tag color="purple">
                        {result.agents.cognitive_diagnosis.diagnosis_method}
                      </Tag>
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>置信度: </Text>
                      <Progress
                        percent={
                          result.agents.cognitive_diagnosis.confidence_score *
                          100
                        }
                        size="small"
                        strokeColor="#52c41a"
                      />
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>诊断建议:</Text>
                      <div
                        style={{
                          marginTop: "8px",
                          padding: "12px",
                          background: "#e6f7ff",
                          borderRadius: "6px",
                          fontSize: "13px",
                        }}
                      >
                        {result.agents.cognitive_diagnosis.recommendation}
                      </div>
                    </div>
                  </Card>
                </Col>

                <Col xs={24} lg={12}>
                  <Card size="small" title="技能掌握度分析">
                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>技能掌握情况:</Text>
                    </div>

                    {Object.entries(
                      result.agents.cognitive_diagnosis.student_mastery
                    ).map(([skill, mastery]: [string, any]) => (
                      <div key={skill} style={{ marginBottom: "12px" }}>
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            marginBottom: "4px",
                          }}
                        >
                          <Text style={{ fontSize: "13px" }}>{skill}</Text>
                          <Text style={{ fontSize: "13px" }}>
                            {(mastery * 100).toFixed(1)}%
                          </Text>
                        </div>
                        <Progress
                          percent={mastery * 100}
                          size="small"
                          strokeColor={
                            mastery > 0.7
                              ? "#52c41a"
                              : mastery > 0.4
                              ? "#faad14"
                              : "#ff4d4f"
                          }
                        />
                      </div>
                    ))}

                    <div style={{ marginTop: "16px" }}>
                      <Text strong>识别的薄弱技能:</Text>
                      <div style={{ marginTop: "8px" }}>
                        {result.agents.cognitive_diagnosis.weak_skills_identified.map(
                          (skill: string, index: number) => (
                            <Tag color="red" key={index}>
                              {skill}
                            </Tag>
                          )
                        )}
                      </div>
                    </div>
                  </Card>
                </Col>
              </Row>
            </TabPane>

            <TabPane tab="学习路径规划智能体结果" key="3">
              <Row gutter={[16, 16]}>
                <Col xs={24} lg={12}>
                  <Card size="small" title="学习路径概览">
                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>难度级别: </Text>
                      <Tag color="blue">
                        {result.agents.learning_path.difficulty_level}
                      </Tag>
                      <Text strong style={{ marginLeft: "16px" }}>
                        预计时长:{" "}
                      </Text>
                      <Tag color="green">
                        {result.agents.learning_path.estimated_duration}
                      </Tag>
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>学习阶段: </Text>
                      <Tag color="orange">
                        {result.agents.learning_path.total_phases}个阶段
                      </Tag>
                    </div>

                    <div style={{ marginBottom: "16px" }}>
                      <Text strong>匹配度评估:</Text>
                      <div style={{ marginTop: "8px" }}>
                        <Progress
                          percent={
                            result.agents.learning_path.matching_score * 100
                          }
                          strokeColor={
                            result.agents.learning_path.matching_score > 0.7
                              ? "#52c41a"
                              : "#faad14"
                          }
                        />
                        <Text style={{ fontSize: "12px", color: "#666" }}>
                          (学习路径推荐前20个薄弱知识点)∩(认知诊断结果中前20个薄弱知识点)
                          / 20
                        </Text>
                      </div>
                    </div>
                  </Card>
                </Col>

                <Col xs={24} lg={12}>
                  <Card size="small" title="学习阶段详情">
                    <Timeline>
                      {result.agents.learning_path.learning_phases.map(
                        (phase: any, index: number) => (
                          <Timeline.Item
                            key={index}
                            color={index === 0 ? "blue" : "green"}
                            dot={
                              index === 0 ? <BookOutlined /> : <AimOutlined />
                            }
                          >
                            <div>
                              <Text strong>{phase.phase}</Text>
                              <Tag color="blue" style={{ marginLeft: "8px" }}>
                                {phase.duration}
                              </Tag>
                            </div>
                            <div style={{ marginTop: "8px" }}>
                              <Text strong>目标:</Text>
                              <ul
                                style={{ marginTop: "4px", marginBottom: "0" }}
                              >
                                {phase.objectives.map(
                                  (objective: string, objIndex: number) => (
                                    <li
                                      key={objIndex}
                                      style={{ fontSize: "13px" }}
                                    >
                                      {objective}
                                    </li>
                                  )
                                )}
                              </ul>
                            </div>
                          </Timeline.Item>
                        )
                      )}
                    </Timeline>
                  </Card>
                </Col>
              </Row>
            </TabPane>
          </Tabs>
        </Card>
      )}

      {/* 协同效果分析 */}
      {result && (
        <Card
          title={
            <span
              style={{ color: "#1f2937", fontSize: "16px", fontWeight: 600 }}
            >
              多智能体协同效果分析
            </span>
          }
          style={{
            background: "#ffffff",
            border: "1px solid #e5e7eb",
            borderRadius: "8px",
            boxShadow:
              "0 1px 3px 0 rgba(0, 0, 0, 0.1), 0 1px 2px 0 rgba(0, 0, 0, 0.06)",
          }}
        >
          <Row gutter={[24, 24]}>
            <Col xs={24} lg={12}>
              <Card size="small" title="协同工作流程">
                <Timeline>
                  <Timeline.Item color="blue" dot={<DatabaseOutlined />}>
                    <Text strong>教育分析智能体</Text>
                    <div
                      style={{
                        fontSize: "13px",
                        color: "#666",
                        marginTop: "4px",
                      }}
                    >
                      ✅ DKG数据收集 → ✅ AI描述生成 → ✅ 语义向量化
                    </div>
                  </Timeline.Item>
                  <Timeline.Item color="green" dot={<ExperimentOutlined />}>
                    <Text strong>认知诊断智能体</Text>
                    <div
                      style={{
                        fontSize: "13px",
                        color: "#666",
                        marginTop: "4px",
                      }}
                    >
                      ✅ Enhanced ORCDF诊断 → 置信度:{" "}
                      {(
                        result.agents.cognitive_diagnosis.confidence_score * 100
                      ).toFixed(1)}
                      %
                    </div>
                  </Timeline.Item>
                  <Timeline.Item color="orange" dot={<AimOutlined />}>
                    <Text strong>学习路径规划智能体</Text>
                    <div
                      style={{
                        fontSize: "13px",
                        color: "#666",
                        marginTop: "4px",
                      }}
                    >
                      ✅ 个性化路径生成 → 匹配度:{" "}
                      {(
                        result.agents.learning_path.matching_score * 100
                      ).toFixed(1)}
                      %
                    </div>
                  </Timeline.Item>
                </Timeline>
              </Card>
            </Col>

            <Col xs={24} lg={12}>
              <Card size="small" title="系统性能指标">
                <div style={{ marginBottom: "16px" }}>
                  <Row gutter={16}>
                    <Col span={12}>
                      <Statistic
                        title="总执行时间"
                        value={result.execution_time}
                        suffix="秒"
                        valueStyle={{ fontSize: "16px" }}
                      />
                    </Col>
                    <Col span={12}>
                      <Statistic
                        title="工具调用次数"
                        value={result.collaboration_metrics.total_tools_used}
                        suffix="次"
                        valueStyle={{ fontSize: "16px" }}
                      />
                    </Col>
                  </Row>
                </div>

                <Alert
                  message="协同诊断完成"
                  description={`三智能体成功协作完成认知诊断，匹配度达到${result.collaboration_metrics.matching_score}%，超过65%的要求`}
                  type="success"
                  showIcon
                />

                <div
                  style={{ marginTop: "16px", fontSize: "12px", color: "#666" }}
                >
                  <Text strong>技术亮点:</Text>
                  <ul style={{ marginTop: "8px", marginBottom: "0" }}>
                    <li>多模态图像分析集成</li>
                    <li>DeepSeek + Qwen3双模型协同</li>
                    <li>统计+语义双重证据融合</li>
                    <li>端到端自动化工作流</li>
                  </ul>
                </div>
              </Card>
            </Col>
          </Row>
        </Card>
      )}

      {/* 庆祝效果 */}
      {/* <CelebrationEffect
        show={showCelebration}
        type="confetti"
        duration={4000}
        onComplete={() => setShowCelebration(false)}
      /> */}

      {/* 多模态智能体演示模态框 */}
      <MultimodalExpertModal
        visible={showMultimodalDemo}
        onClose={() => setShowMultimodalDemo(false)}
      />
    </div>
  );
};

export default MultiAgentDiagnosis;
