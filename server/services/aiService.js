const OpenAI = require('openai');
const { v4: uuidv4 } = require('uuid');

// Initialize OpenAI client
const openai = new OpenAI({
  apiKey: process.env.OPENAI_API_KEY,
});

class AIService {
  constructor() {
    this.model = 'gpt-4';
    this.maxTokens = 2000;
    this.temperature = 0.7;
  }

  // Generate flashcards from text content
  async generateFlashcardsFromText(text, options = {}) {
    const {
      category = 'general',
      difficulty = 'beginner',
      language = 'en',
      count = 10,
      sdgTargets = [],
      learningStyle = 'visual'
    } = options;

    try {
      const prompt = this.buildFlashcardPrompt(text, {
        category,
        difficulty,
        language,
        count,
        sdgTargets,
        learningStyle
      });

      const response = await openai.chat.completions.create({
        model: this.model,
        messages: [
          {
            role: 'system',
            content: 'You are an expert educational content creator specializing in creating high-quality flashcards for sustainable development education.'
          },
          {
            role: 'user',
            content: prompt
          }
        ],
        max_tokens: this.maxTokens,
        temperature: this.temperature,
      });

      const content = response.choices[0].message.content;
      return this.parseFlashcardResponse(content, options);
    } catch (error) {
      console.error('Error generating flashcards:', error);
      throw new Error('Failed to generate flashcards');
    }
  }

  // Generate flashcards from topic
  async generateFlashcardsFromTopic(topic, options = {}) {
    const {
      category = 'general',
      difficulty = 'beginner',
      language = 'en',
      count = 10,
      sdgTargets = [],
      learningStyle = 'visual'
    } = options;

    try {
      const prompt = this.buildTopicPrompt(topic, {
        category,
        difficulty,
        language,
        count,
        sdgTargets,
        learningStyle
      });

      const response = await openai.chat.completions.create({
        model: this.model,
        messages: [
          {
            role: 'system',
            content: 'You are an expert educational content creator specializing in creating comprehensive flashcard sets for sustainable development topics.'
          },
          {
            role: 'user',
            content: prompt
          }
        ],
        max_tokens: this.maxTokens,
        temperature: this.temperature,
      });

      const content = response.choices[0].message.content;
      return this.parseFlashcardResponse(content, options);
    } catch (error) {
      console.error('Error generating flashcards from topic:', error);
      throw new Error('Failed to generate flashcards from topic');
    }
  }

  // Build prompt for text-based flashcard generation
  buildFlashcardPrompt(text, options) {
    const { category, difficulty, language, count, sdgTargets, learningStyle } = options;
    
    const sdgContext = this.getSDGContext(sdgTargets);
    const categoryContext = this.getCategoryContext(category);
    const difficultyContext = this.getDifficultyContext(difficulty);
    const learningStyleContext = this.getLearningStyleContext(learningStyle);

    return `
Create ${count} high-quality flashcards based on the following text:

TEXT: ${text}

REQUIREMENTS:
- Category: ${categoryContext}
- Difficulty Level: ${difficultyContext}
- Language: ${language}
- Learning Style: ${learningStyleContext}
- SDG Focus: ${sdgContext}

FLASHCARD FORMAT:
Each flashcard should be in this exact JSON format:
{
  "front": "Question or concept",
  "back": "Answer or explanation",
  "title": "Brief title",
  "tags": ["relevant", "tags"],
  "sdgTargets": [{"sdg": 2, "target": "2.1", "description": "End hunger"}]
}

GUIDELINES:
1. Make content engaging and culturally appropriate
2. Ensure accuracy and educational value
3. Include practical examples when relevant
4. Use clear, concise language
5. Focus on actionable knowledge
6. Include visual cues in descriptions if relevant

Return only the JSON array of flashcards, no additional text.
`;
  }

  // Build prompt for topic-based flashcard generation
  buildTopicPrompt(topic, options) {
    const { category, difficulty, language, count, sdgTargets, learningStyle } = options;
    
    const sdgContext = this.getSDGContext(sdgTargets);
    const categoryContext = this.getCategoryContext(category);
    const difficultyContext = this.getDifficultyContext(difficulty);
    const learningStyleContext = this.getLearningStyleContext(learningStyle);

    return `
Create ${count} comprehensive flashcards about: ${topic}

REQUIREMENTS:
- Category: ${categoryContext}
- Difficulty Level: ${difficultyContext}
- Language: ${language}
- Learning Style: ${learningStyleContext}
- SDG Focus: ${sdgContext}

FLASHCARD FORMAT:
Each flashcard should be in this exact JSON format:
{
  "front": "Question or concept",
  "back": "Answer or explanation",
  "title": "Brief title",
  "tags": ["relevant", "tags"],
  "sdgTargets": [{"sdg": 2, "target": "2.1", "description": "End hunger"}]
}

GUIDELINES:
1. Cover fundamental concepts to advanced applications
2. Include practical, real-world examples
3. Focus on sustainable development impact
4. Make content accessible and engaging
5. Include cultural considerations
6. Provide actionable insights

Return only the JSON array of flashcards, no additional text.
`;
  }

  // Get SDG-specific context
  getSDGContext(sdgTargets) {
    if (!sdgTargets || sdgTargets.length === 0) {
      return 'General sustainable development knowledge';
    }

    const sdgDescriptions = {
      2: 'Zero Hunger - Focus on agricultural practices, food security, and nutrition',
      3: 'Good Health & Well-being - Focus on health education, disease prevention, and wellness',
      4: 'Quality Education - Focus on learning methodologies, educational access, and skill development'
    };

    return sdgTargets.map(sdg => sdgDescriptions[sdg] || `SDG ${sdg}`).join(', ');
  }

  // Get category-specific context
  getCategoryContext(category) {
    const contexts = {
      agriculture: 'Agricultural practices, farming techniques, crop management, sustainable farming',
      health: 'Health education, disease prevention, wellness practices, medical knowledge',
      nutrition: 'Nutritional science, healthy eating, food groups, dietary guidelines',
      education: 'Learning methodologies, teaching strategies, educational psychology',
      general: 'General knowledge and concepts'
    };

    return contexts[category] || contexts.general;
  }

  // Get difficulty-specific context
  getDifficultyContext(difficulty) {
    const contexts = {
      beginner: 'Basic concepts, fundamental knowledge, simple explanations',
      intermediate: 'Moderate complexity, practical applications, detailed explanations',
      advanced: 'Complex concepts, advanced applications, in-depth analysis'
    };

    return contexts[difficulty] || contexts.beginner;
  }

  // Get learning style context
  getLearningStyleContext(learningStyle) {
    const contexts = {
      visual: 'Include visual descriptions, diagrams, and spatial concepts',
      auditory: 'Focus on verbal explanations, sound-based learning, and listening skills',
      kinesthetic: 'Include hands-on activities, movement-based learning, and practical exercises',
      reading: 'Text-heavy content, detailed explanations, and written instructions'
    };

    return contexts[learningStyle] || contexts.visual;
  }

  // Parse AI response into structured flashcard data
  parseFlashcardResponse(content, options) {
    try {
      // Extract JSON from response
      const jsonMatch = content.match(/\[[\s\S]*\]/);
      if (!jsonMatch) {
        throw new Error('No valid JSON found in response');
      }

      const flashcards = JSON.parse(jsonMatch[0]);
      
      return flashcards.map((card, index) => ({
        id: uuidv4(),
        title: card.title || `Flashcard ${index + 1}`,
        front: card.front,
        back: card.back,
        tags: card.tags || [],
        sdgTargets: card.sdgTargets || [],
        category: options.category || 'general',
        difficulty: options.difficulty || 'beginner',
        language: options.language || 'en',
        learningStyle: options.learningStyle || 'visual',
        aiGenerated: true,
        aiModel: this.model,
        aiPrompt: content.substring(0, 200) + '...',
        aiConfidence: 0.8
      }));
    } catch (error) {
      console.error('Error parsing flashcard response:', error);
      throw new Error('Failed to parse AI response');
    }
  }

  // Generate flashcard set metadata
  async generateSetMetadata(topic, options = {}) {
    try {
      const prompt = `
Generate metadata for a flashcard set about: ${topic}

Requirements:
- Category: ${options.category || 'general'}
- Difficulty: ${options.difficulty || 'beginner'}
- Language: ${options.language || 'en'}
- SDG Focus: ${this.getSDGContext(options.sdgTargets || [])}

Generate a JSON response with:
{
  "title": "Engaging title for the flashcard set",
  "description": "Comprehensive description of what the set covers",
  "learningObjectives": ["objective1", "objective2", "objective3"],
  "prerequisites": ["prerequisite1", "prerequisite2"],
  "estimatedStudyTime": 30,
  "tags": ["tag1", "tag2", "tag3"]
}

Return only the JSON, no additional text.
`;

      const response = await openai.chat.completions.create({
        model: this.model,
        messages: [
          {
            role: 'system',
            content: 'You are an expert educational content curator.'
          },
          {
            role: 'user',
            content: prompt
          }
        ],
        max_tokens: 1000,
        temperature: 0.7,
      });

      const content = response.choices[0].message.content;
      const jsonMatch = content.match(/\{[\s\S]*\}/);
      
      if (!jsonMatch) {
        throw new Error('No valid JSON found in metadata response');
      }

      return JSON.parse(jsonMatch[0]);
    } catch (error) {
      console.error('Error generating set metadata:', error);
      return {
        title: `${topic} Flashcards`,
        description: `Comprehensive flashcard set covering ${topic}`,
        learningObjectives: [`Understand ${topic}`],
        prerequisites: [],
        estimatedStudyTime: 30,
        tags: [topic.toLowerCase()]
      };
    }
  }

  // Translate flashcards to different languages
  async translateFlashcards(flashcards, targetLanguage) {
    try {
      const prompt = `
Translate the following flashcards to ${targetLanguage}:

${JSON.stringify(flashcards, null, 2)}

Requirements:
- Maintain educational accuracy
- Preserve cultural context
- Keep the same structure
- Ensure natural language flow

Return only the translated JSON array.
`;

      const response = await openai.chat.completions.create({
        model: this.model,
        messages: [
          {
            role: 'system',
            content: 'You are an expert translator specializing in educational content.'
          },
          {
            role: 'user',
            content: prompt
          }
        ],
        max_tokens: this.maxTokens,
        temperature: 0.3,
      });

      const content = response.choices[0].message.content;
      const jsonMatch = content.match(/\[[\s\S]*\]/);
      
      if (!jsonMatch) {
        throw new Error('No valid JSON found in translation response');
      }

      return JSON.parse(jsonMatch[0]);
    } catch (error) {
      console.error('Error translating flashcards:', error);
      throw new Error('Failed to translate flashcards');
    }
  }

  // Generate alternative explanations for flashcards
  async generateAlternativeExplanations(flashcard, count = 3) {
    try {
      const prompt = `
Generate ${count} alternative explanations for this flashcard:

Front: ${flashcard.front}
Back: ${flashcard.back}

Requirements:
- Maintain the same educational value
- Use different approaches (examples, analogies, step-by-step)
- Keep the same difficulty level
- Ensure accuracy

Return only a JSON array of alternative explanations.
`;

      const response = await openai.chat.completions.create({
        model: this.model,
        messages: [
          {
            role: 'system',
            content: 'You are an expert educator creating alternative explanations.'
          },
          {
            role: 'user',
            content: prompt
          }
        ],
        max_tokens: 1000,
        temperature: 0.8,
      });

      const content = response.choices[0].message.content;
      const jsonMatch = content.match(/\[[\s\S]*\]/);
      
      if (!jsonMatch) {
        throw new Error('No valid JSON found in alternative explanations response');
      }

      return JSON.parse(jsonMatch[0]);
    } catch (error) {
      console.error('Error generating alternative explanations:', error);
      return [];
    }
  }
}

module.exports = new AIService();
