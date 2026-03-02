import { getApiConfig } from '../utils/apiConfig';

export interface MultimodalAnalysisRequest {
  imageUrl?: string;
  imageBase64?: string;
  problemText?: string;
  analysisType?: 'description' | 'deep_analysis' | 'full';
}

export interface LaTeXFormula {
  latex: string;
  raw: string;
}

export interface MultimodalAnalysisResponse {
  success: boolean;
  data?: {
    image_description?: string;
    key_elements?: string[];
    identified_skills?: string[];
    multimodal_role?: string;
    cognitive_difficulty?: string[];
    solution_guidance?: string;
    latex_formulas?: LaTeXFormula[];
    analysis_phase?: string;
    status?: string;
  };
  error?: string;
  message?: string;
}

/**
 * 调用多模态API进行图像分析
 */
export const analyzeImageWithMultimodal = async (
  request: MultimodalAnalysisRequest
): Promise<MultimodalAnalysisResponse> => {
  try {
    const config = getApiConfig();
    
    // 构建请求数据
    const requestData = {
      image_url: request.imageUrl,
      image_base64: request.imageBase64,
      problem_text: request.problemText || '',
      analysis_type: request.analysisType || 'full'
    };

    console.log('🚀 调用多模态分析API:', requestData);

    const response = await fetch(`${config.baseUrl}/api/v1/multimodal/analyze`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestData),
    });

    if (!response.ok) {
      throw new Error(`API请求失败: ${response.status} ${response.statusText}`);
    }

    const result = await response.json();
    console.log('✅ 后端返回的原始数据:', result);
    console.log('✅ result.data:', result.data);
    console.log('✅ result.data.image_description:', result.data?.image_description);

    return {
      success: true,
      data: result.data || result
    };

  } catch (error) {
    console.error('❌ 多模态分析失败:', error);
    
    // 返回模拟数据作为降级方案
    return {
      success: false,
      error: error instanceof Error ? error.message : '未知错误',
      data: {
        image_description: "图像显示了一个教育题目的分析框架，包含四个主要智能体模块的描述",
        key_elements: [
          "知识图谱结构分析智能体：从宏观和结构化的角度解读题目和技能的重要性",
          "教育学内容分析智能体：解读题目难度、分析全局易错性",
          "多模态分析智能体：详细、客观地描述图片的内容，不进行任何推理",
          "学生行为模式分析智能体：学生画像"
        ],
        identified_skills: [
          "知识图谱分析",
          "教育内容理解", 
          "多模态信息处理",
          "学生行为分析"
        ],
        multimodal_role: "图像提供了完整的智能体系统架构信息，展示了四个不同智能体的职责分工和协作关系",
        cognitive_difficulty: [
          "需要理解多个智能体模块的协作机制",
          "涉及跨领域知识整合",
          "要求对教育诊断流程的深度理解"
        ],
        solution_guidance: "通过分析图像中的智能体架构，理解各智能体的职责分工，掌握多智能体协同诊断的工作流程",
        latex_formulas: [
          {
            latex: "$Q^*(s,a) = E[R_{t+1} + \\gamma \\max_{a'} Q^*(S_{t+1}, a')]$",
            raw: "Q^*(s,a) = E[R_{t+1} + \\gamma \\max_{a'} Q^*(S_{t+1}, a')]"
          }
        ],
        analysis_phase: "fallback",
        status: "mock_data"
      }
    };
  }
};

/**
 * 将图片文件转换为Base64
 */
export const convertImageToBase64 = (file: File): Promise<string> => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      // 移除data:image/...;base64,前缀
      const base64 = result.split(',')[1];
      resolve(base64);
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
};

/**
 * 分析示例图片
 */
export const analyzeExampleImage = async (): Promise<MultimodalAnalysisResponse> => {
  const exampleImageUrl = '/pictures/problem_exaple.png';
  
  try {
    // 获取图片并转换为base64
    const response = await fetch(exampleImageUrl);
    const blob = await response.blob();
    
    return new Promise((resolve) => {
      const reader = new FileReader();
      reader.onload = async () => {
        const base64 = (reader.result as string).split(',')[1];
        
        const result = await analyzeImageWithMultimodal({
          imageBase64: base64,
          problemText: "请分析这个教育智能体系统的架构图，识别各个智能体模块的功能和协作关系。",
          analysisType: 'full'
        });
        
        resolve(result);
      };
      reader.readAsDataURL(blob);
    });
    
  } catch (error) {
    console.error('❌ 示例图片分析失败:', error);
    return {
      success: false,
      error: error instanceof Error ? error.message : '示例图片分析失败'
    };
  }
};

/**
 * 检查多模态API服务状态
 */
export const checkMultimodalServiceStatus = async (): Promise<boolean> => {
  try {
    const config = getApiConfig();
    const response = await fetch(`${config.baseUrl}/api/v1/multimodal/status`, {
      method: 'GET',
      headers: {
        'Content-Type': 'application/json',
      },
    });
    
    return response.ok;
  } catch (error) {
    console.error('❌ 多模态服务状态检查失败:', error);
    return false;
  }
};
