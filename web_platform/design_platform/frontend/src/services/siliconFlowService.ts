/**
 * 硅基流动AI服务
 * 提供与AI模型的对话功能
 */

import { mockDatabase } from './mockDatabase';

interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

class SiliconFlowService {
  private apiKey: string;
  private baseUrl: string;
  private model: string;

  constructor() {
    // 从环境变量或配置中获取API密钥
    this.apiKey = process.env.REACT_APP_SILICONFLOW_API_KEY || 'sk-nncubqwtmpkzknkqepoyhqapagmllicumpbpwsxsqaapvtsz';
    this.baseUrl = process.env.REACT_APP_SILICONFLOW_BASE_URL || 'https://api.siliconflow.cn/v1/chat/completions';
    this.model = process.env.REACT_APP_SILICONFLOW_MODEL || 'Qwen/Qwen2.5-7B-Instruct';
  }

  /**
   * 流式聊天对话
   * @param message 用户消息
   * @param history 历史对话记录
   * @param onChunk 接收到数据块时的回调
   * @param onComplete 完成时的回调
   * @param onError 错误时的回调
   */
  async chatStream(
    message: string,
    history: ChatMessage[] = [],
    onChunk: (chunk: string) => void,
    onComplete: () => void,
    onError: (error: string) => void,
    onToolCall?: (status: string) => void
  ): Promise<void> {
    try {
      // 模拟工具调用过程
      if (onToolCall) {
        onToolCall('正在分析用户请求...');
        await new Promise(resolve => setTimeout(resolve, 500));

        onToolCall('正在查询学生数据库...');
        await new Promise(resolve => setTimeout(resolve, 800));
      }

      // 工具调用：获取相关数据
      const toolData = mockDatabase.parseRequestAndGetData(message);
      let contextInfo = '';
      let foundDataCount = 0;

      if (toolData.student) {
        foundDataCount++;
        contextInfo += `\n\n[工具调用结果 - 学生信息]\n学生姓名: ${toolData.student.name}\n学生ID: ${toolData.student.id}\n年级班级: ${toolData.student.grade} ${toolData.student.class}\n整体表现: ${(toolData.student.overallPerformance * 100).toFixed(1)}%\n学习科目: ${toolData.student.subjects.join(', ')}\n最后活跃: ${toolData.student.lastActive}`;
      }

      if (toolData.diagnosisData && toolData.diagnosisData.length > 0) {
        foundDataCount++;
        if (onToolCall) {
          onToolCall('正在查询认知诊断数据...');
          await new Promise(resolve => setTimeout(resolve, 600));
        }
        const diagnosis = toolData.diagnosisData[0];
        contextInfo += `\n\n[工具调用结果 - 认知诊断数据]\n学科: ${diagnosis.subject}\n整体掌握度: ${(diagnosis.overallMastery * 100).toFixed(1)}%\n知识点掌握情况:\n`;
        Object.entries(diagnosis.knowledgePoints).forEach(([point, score]) => {
          contextInfo += `- ${point}: ${((score as number) * 100).toFixed(1)}%\n`;
        });
        contextInfo += `薄弱环节: ${diagnosis.weakAreas.join(', ')}\n优势领域: ${diagnosis.strongAreas.join(', ')}`;
      }

      if (toolData.classAnalysis) {
        foundDataCount++;
        if (onToolCall) {
          onToolCall('正在分析班级数据...');
          await new Promise(resolve => setTimeout(resolve, 700));
        }
        const analysis = toolData.classAnalysis;
        contextInfo += `\n\n[工具调用结果 - 班级分析]\n班级: ${analysis.classInfo.className}\n学生总数: ${analysis.studentCount}人\n平均表现: ${(analysis.classInfo.averagePerformance * 100).toFixed(1)}%\n表现分布:\n- 优秀(85%+): ${analysis.performanceDistribution.excellent}人\n- 良好(75-85%): ${analysis.performanceDistribution.good}人\n- 中等(60-75%): ${analysis.performanceDistribution.average}人\n- 需要提升(<60%): ${analysis.performanceDistribution.needsImprovement}人`;
      }

      // 显示找到的数据统计
      if (onToolCall && foundDataCount > 0) {
        onToolCall(`找到了 ${foundDataCount} 条相关数据，正在生成回答...`);
        await new Promise(resolve => setTimeout(resolve, 500));
      }

      const messages: ChatMessage[] = [
        {
          role: 'system',
          content: `你是一个专业的教师助手AI，专门帮助教师处理各种教学相关的任务。你具备以下能力：

1. 认知诊断分析：能够分析学生的学习状态和知识掌握情况
2. 学习路径推荐：基于学生情况提供个性化的学习建议
3. 教学内容生成：协助教师创建教学材料和评估内容
4. 数据分析解读：帮助教师理解学生的学习数据和表现

你可以访问学校的数据库系统，获取学生信息、诊断数据、班级分析等。当用户询问具体学生或班级情况时，请基于提供的数据给出专业分析和建议。

请用专业、友好的语气回答问题，提供实用的建议和解决方案。${contextInfo ? '\n\n当前查询的相关数据:' + contextInfo : ''}`
        },
        ...history,
        {
          role: 'user',
          content: message
        }
      ];

      const response = await fetch(this.baseUrl, {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${this.apiKey}`,
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          model: this.model,
          messages: messages,
          temperature: 0.7,
          max_tokens: 2000,
          stream: true
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      const reader = response.body?.getReader();
      if (!reader) {
        throw new Error('无法获取响应流');
      }

      const decoder = new TextDecoder();
      let buffer = '';

      try {
        while (true) {
          const { done, value } = await reader.read();
          
          if (done) {
            break;
          }

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split('\n');
          buffer = lines.pop() || '';

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              const data = line.slice(6);
              
              if (data.trim() === '[DONE]') {
                onComplete();
                return;
              }

              try {
                const parsed = JSON.parse(data);
                const content = parsed.choices?.[0]?.delta?.content;
                
                if (content) {
                  onChunk(content);
                }
              } catch (e) {
                // 忽略解析错误，继续处理下一行
                console.debug('解析数据块失败:', e);
              }
            }
          }
        }
      } finally {
        reader.releaseLock();
      }

      onComplete();
    } catch (error) {
      console.error('聊天流式请求失败:', error);
      onError(error instanceof Error ? error.message : '未知错误');
    }
  }

  /**
   * 生成认知诊断报告
   * @param studentId 学生ID
   * @param diagnosisData 诊断数据
   */
  async generateDiagnosisReport(studentId: string, diagnosisData: any): Promise<string> {
    const prompt = `请基于以下学生诊断数据，生成一份详细的认知诊断报告：

学生ID: ${studentId}
诊断数据: ${JSON.stringify(diagnosisData, null, 2)}

请包含以下内容：
1. 学生整体学习状态评估
2. 各知识点掌握情况分析
3. 学习优势和薄弱环节
4. 具体的改进建议
5. 后续学习重点

请用专业但易懂的语言撰写报告。`;

    return new Promise((resolve, reject) => {
      let report = '';
      
      this.chatStream(
        prompt,
        [],
        (chunk) => {
          report += chunk;
        },
        () => {
          resolve(report);
        },
        (error) => {
          reject(new Error(error));
        }
      );
    });
  }

  /**
   * 推荐学习路径
   * @param studentId 学生ID
   * @param subject 学科
   * @param currentLevel 当前水平
   */
  async recommendLearningPath(studentId: string, subject: string, currentLevel?: string): Promise<string> {
    const prompt = `请为学生${studentId}推荐${subject}学科的学习路径。

${currentLevel ? `当前水平: ${currentLevel}` : ''}

请提供：
1. 学习目标设定
2. 分阶段学习计划
3. 每个阶段的重点内容
4. 推荐的学习资源和方法
5. 评估和调整建议

请确保路径具有可操作性和个性化特点。`;

    return new Promise((resolve, reject) => {
      let path = '';
      
      this.chatStream(
        prompt,
        [],
        (chunk) => {
          path += chunk;
        },
        () => {
          resolve(path);
        },
        (error) => {
          reject(new Error(error));
        }
      );
    });
  }
}

export const siliconFlowService = new SiliconFlowService();
export default siliconFlowService;
