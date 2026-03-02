/**
 * 模拟数据库服务
 * 提供学生、课程、诊断等数据
 */

export interface Student {
  id: string;
  name: string;
  grade: string;
  class: string;
  subjects: string[];
  overallPerformance: number;
  lastActive: string;
}

export interface DiagnosisData {
  studentId: string;
  subject: string;
  knowledgePoints: Record<string, number>;
  overallMastery: number;
  weakAreas: string[];
  strongAreas: string[];
  recommendations: string[];
  lastUpdated: string;
}

export interface LearningPath {
  studentId: string;
  subject: string;
  currentLevel: string;
  targetLevel: string;
  steps: Array<{
    id: string;
    title: string;
    description: string;
    estimatedTime: string;
    difficulty: 'easy' | 'medium' | 'hard';
    completed: boolean;
  }>;
  estimatedCompletionTime: string;
}

export interface ClassData {
  classId: string;
  className: string;
  grade: string;
  studentCount: number;
  averagePerformance: number;
  subjectPerformance: Record<string, number>;
  recentActivities: Array<{
    date: string;
    activity: string;
    performance: number;
  }>;
}

class MockDatabase {
  private students: Student[] = [
    {
      id: '123',
      name: '张三',
      grade: '八年级',
      class: '八年级1班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.75,
      lastActive: '2024-01-15'
    },
    {
      id: '124',
      name: '李四',
      grade: '八年级',
      class: '八年级1班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.68,
      lastActive: '2024-01-14'
    },
    {
      id: '125',
      name: '王五',
      grade: '八年级',
      class: '八年级1班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.82,
      lastActive: '2024-01-15'
    },
    {
      id: '126',
      name: '赵六',
      grade: '八年级',
      class: '八年级1班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.91,
      lastActive: '2024-01-15'
    },
    {
      id: '127',
      name: '孙七',
      grade: '八年级',
      class: '八年级1班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.58,
      lastActive: '2024-01-13'
    },
    {
      id: '128',
      name: '周八',
      grade: '八年级',
      class: '八年级2班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.73,
      lastActive: '2024-01-15'
    },
    {
      id: '129',
      name: '吴九',
      grade: '八年级',
      class: '八年级2班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.86,
      lastActive: '2024-01-14'
    },
    {
      id: '130',
      name: '郑十',
      grade: '八年级',
      class: '八年级2班',
      subjects: ['数学', '语文', '英语', '物理'],
      overallPerformance: 0.64,
      lastActive: '2024-01-12'
    }
  ];

  private diagnosisData: DiagnosisData[] = [
    {
      studentId: '123',
      subject: '数学',
      knowledgePoints: {
        '基础运算': 0.85,
        '代数方程': 0.65,
        '几何图形': 0.78,
        '函数概念': 0.45,
        '统计概率': 0.72
      },
      overallMastery: 0.69,
      weakAreas: ['函数概念', '代数方程'],
      strongAreas: ['基础运算', '几何图形'],
      recommendations: [
        '加强函数概念的理解，多做相关练习题',
        '重点复习代数方程的解法步骤',
        '保持几何图形的优势，可以尝试更复杂的题型'
      ],
      lastUpdated: '2024-01-15'
    },
    {
      studentId: '124',
      subject: '数学',
      knowledgePoints: {
        '基础运算': 0.72,
        '代数方程': 0.58,
        '几何图形': 0.65,
        '函数概念': 0.52,
        '统计概率': 0.68
      },
      overallMastery: 0.63,
      weakAreas: ['代数方程', '函数概念'],
      strongAreas: ['基础运算', '统计概率'],
      recommendations: [
        '需要加强代数方程的基础训练',
        '函数概念理解需要从基础开始',
        '可以通过实际问题加深理解'
      ],
      lastUpdated: '2024-01-14'
    },
    {
      studentId: '125',
      subject: '数学',
      knowledgePoints: {
        '基础运算': 0.92,
        '代数方程': 0.88,
        '几何图形': 0.85,
        '函数概念': 0.78,
        '统计概率': 0.82
      },
      overallMastery: 0.85,
      weakAreas: ['函数概念'],
      strongAreas: ['基础运算', '代数方程', '几何图形'],
      recommendations: [
        '整体表现优秀，可以挑战更高难度题目',
        '函数概念可以通过综合应用题加强',
        '建议参与数学竞赛提升能力'
      ],
      lastUpdated: '2024-01-15'
    }
  ];

  private learningPaths: LearningPath[] = [
    {
      studentId: '123',
      subject: '数学',
      currentLevel: '中等',
      targetLevel: '良好',
      steps: [
        {
          id: 'step1',
          title: '函数基础概念复习',
          description: '重新学习函数的定义、性质和基本类型',
          estimatedTime: '2周',
          difficulty: 'medium',
          completed: false
        },
        {
          id: 'step2',
          title: '代数方程强化训练',
          description: '系统练习一元一次方程和二元一次方程组',
          estimatedTime: '3周',
          difficulty: 'medium',
          completed: false
        },
        {
          id: 'step3',
          title: '综合应用练习',
          description: '结合实际问题，综合运用所学知识',
          estimatedTime: '2周',
          difficulty: 'hard',
          completed: false
        }
      ],
      estimatedCompletionTime: '7周'
    }
  ];

  private classData: ClassData[] = [
    {
      classId: 'class_801',
      className: '八年级1班',
      grade: '八年级',
      studentCount: 35,
      averagePerformance: 0.75,
      subjectPerformance: {
        '数学': 0.72,
        '语文': 0.78,
        '英语': 0.74,
        '物理': 0.69
      },
      recentActivities: [
        {
          date: '2024-01-15',
          activity: '数学单元测试',
          performance: 0.76
        },
        {
          date: '2024-01-12',
          activity: '语文作文练习',
          performance: 0.81
        },
        {
          date: '2024-01-10',
          activity: '英语听力测试',
          performance: 0.73
        }
      ]
    }
  ];

  // 获取学生信息
  getStudent(studentId: string): Student | null {
    return this.students.find(s => s.id === studentId) || null;
  }

  // 获取学生诊断数据
  getDiagnosisData(studentId: string, subject?: string): DiagnosisData[] {
    let data = this.diagnosisData.filter(d => d.studentId === studentId);
    if (subject) {
      data = data.filter(d => d.subject === subject);
    }
    return data;
  }

  // 获取学习路径
  getLearningPath(studentId: string, subject?: string): LearningPath[] {
    let paths = this.learningPaths.filter(p => p.studentId === studentId);
    if (subject) {
      paths = paths.filter(p => p.subject === subject);
    }
    return paths;
  }

  // 获取班级数据
  getClassData(classId: string): ClassData | null {
    return this.classData.find(c => c.classId === classId) || null;
  }

  // 获取所有学生列表
  getAllStudents(): Student[] {
    return this.students;
  }

  // 搜索学生
  searchStudents(query: string): Student[] {
    const lowerQuery = query.toLowerCase();
    return this.students.filter(s => 
      s.name.toLowerCase().includes(lowerQuery) ||
      s.id.includes(lowerQuery) ||
      s.class.toLowerCase().includes(lowerQuery)
    );
  }

  // 获取班级整体分析
  getClassAnalysis(classId: string): any {
    const classInfo = this.getClassData(classId);
    if (!classInfo) return null;

    const classStudents = this.students.filter(s => s.class === classInfo.className);
    
    return {
      classInfo,
      studentCount: classStudents.length,
      performanceDistribution: {
        excellent: classStudents.filter(s => s.overallPerformance >= 0.85).length,
        good: classStudents.filter(s => s.overallPerformance >= 0.75 && s.overallPerformance < 0.85).length,
        average: classStudents.filter(s => s.overallPerformance >= 0.60 && s.overallPerformance < 0.75).length,
        needsImprovement: classStudents.filter(s => s.overallPerformance < 0.60).length
      },
      topPerformers: classStudents
        .sort((a, b) => b.overallPerformance - a.overallPerformance)
        .slice(0, 5),
      strugglingStudents: classStudents
        .sort((a, b) => a.overallPerformance - b.overallPerformance)
        .slice(0, 3)
    };
  }

  // 工具调用：解析用户请求并返回相关数据
  parseRequestAndGetData(message: string): any {
    const lowerMessage = message.toLowerCase();
    
    // 检测学生ID
    const studentIdMatch = message.match(/学生(\d+)|学生([a-zA-Z0-9]+)/);
    const studentNameMatch = message.match(/([张李王赵刘陈杨黄周吴徐孙胡朱高林何郭马罗梁宋郑谢韩唐冯于董萧程曹袁邓许傅沈曾彭吕苏卢蒋蔡贾丁魏薛叶阎余潘杜戴夏钟汪田任姜范方石姚谭廖邹熊金陆郝孔白崔康毛邱秦江史顾侯邵孟龙万段漕钱汤尹黎易常武乔贺赖龚文][一-龥]{1,2})/);
    
    let result: any = {};
    
    if (studentIdMatch) {
      const studentId = studentIdMatch[1] || studentIdMatch[2];
      const student = this.getStudent(studentId);
      if (student) {
        result.student = student;
        result.diagnosisData = this.getDiagnosisData(studentId);
        result.learningPaths = this.getLearningPath(studentId);
      }
    } else if (studentNameMatch) {
      const studentName = studentNameMatch[1];
      const student = this.students.find(s => s.name === studentName);
      if (student) {
        result.student = student;
        result.diagnosisData = this.getDiagnosisData(student.id);
        result.learningPaths = this.getLearningPath(student.id);
      }
    }
    
    // 检测班级分析请求
    if (lowerMessage.includes('班级') || lowerMessage.includes('整体') || lowerMessage.includes('全班')) {
      result.classAnalysis = this.getClassAnalysis('class_801');
    }
    
    // 检测学科
    const subjects = ['数学', '语文', '英语', '物理', '化学', '生物', '历史', '地理'];
    const mentionedSubject = subjects.find(subject => message.includes(subject));
    if (mentionedSubject) {
      result.subject = mentionedSubject;
    }
    
    return result;
  }
}

export const mockDatabase = new MockDatabase();
export default mockDatabase;
