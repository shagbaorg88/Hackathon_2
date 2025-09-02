const express = require('express');
const Joi = require('joi');

const aiService = require('../services/aiService');
const { authenticateToken, checkUsageLimits } = require('../middleware/auth');
const User = require('../models/User');
const FlashcardSet = require('../models/FlashcardSet');
const Flashcard = require('../models/Flashcard');

const router = express.Router();

// Validation schemas
const generateFromTextSchema = Joi.object({
  text: Joi.string().min(10).max(10000).required(),
  category: Joi.string().valid('agriculture', 'health', 'nutrition', 'education', 'general').default('general'),
  difficulty: Joi.string().valid('beginner', 'intermediate', 'advanced').default('beginner'),
  language: Joi.string().valid('en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw').default('en'),
  count: Joi.number().integer().min(1).max(50).default(10),
  sdgTargets: Joi.array().items(Joi.number().valid(2, 3, 4)).default([]),
  learningStyle: Joi.string().valid('visual', 'auditory', 'kinesthetic', 'reading').default('visual'),
  setTitle: Joi.string().max(200),
  setDescription: Joi.string().max(1000)
});

const generateFromTopicSchema = Joi.object({
  topic: Joi.string().min(3).max(200).required(),
  category: Joi.string().valid('agriculture', 'health', 'nutrition', 'education', 'general').default('general'),
  difficulty: Joi.string().valid('beginner', 'intermediate', 'advanced').default('beginner'),
  language: Joi.string().valid('en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw').default('en'),
  count: Joi.number().integer().min(1).max(50).default(10),
  sdgTargets: Joi.array().items(Joi.number().valid(2, 3, 4)).default([]),
  learningStyle: Joi.string().valid('visual', 'auditory', 'kinesthetic', 'reading').default('visual')
});

const translateSchema = Joi.object({
  flashcardIds: Joi.array().items(Joi.string()).min(1).required(),
  targetLanguage: Joi.string().valid('en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw').required()
});

// Generate flashcards from text
router.post('/generate-from-text', authenticateToken, checkUsageLimits, async (req, res) => {
  try {
    // Validate input
    const { error, value } = generateFromTextSchema.validate(req.body);
    if (error) {
      return res.status(400).json({
        success: false,
        message: 'Validation error',
        errors: error.details.map(detail => detail.message)
      });
    }

    const {
      text,
      category,
      difficulty,
      language,
      count,
      sdgTargets,
      learningStyle,
      setTitle,
      setDescription
    } = value;

    // Generate flashcards using AI
    const flashcards = await aiService.generateFlashcardsFromText(text, {
      category,
      difficulty,
      language,
      count,
      sdgTargets,
      learningStyle
    });

    // Generate set metadata
    const setMetadata = await aiService.generateSetMetadata(setTitle || 'Generated from Text', {
      category,
      difficulty,
      language,
      sdgTargets
    });

    // Create flashcard set
    const flashcardSet = new FlashcardSet({
      title: setTitle || setMetadata.title,
      description: setDescription || setMetadata.description,
      category,
      difficulty,
      language,
      sdgTargets: sdgTargets.map(sdg => ({
        sdg,
        target: `${sdg}.1`,
        description: `SDG ${sdg} target`
      })),
      creator: req.user._id,
      totalCards: flashcards.length,
      estimatedStudyTime: setMetadata.estimatedStudyTime,
      learningObjectives: setMetadata.learningObjectives,
      prerequisites: setMetadata.prerequisites,
      tags: setMetadata.tags,
      aiGenerated: true,
      aiModel: 'gpt-4',
      aiConfidence: 0.8
    });

    await flashcardSet.save();

    // Create flashcards
    const createdFlashcards = [];
    for (let i = 0; i < flashcards.length; i++) {
      const flashcard = new Flashcard({
        title: flashcards[i].title,
        front: flashcards[i].front,
        back: flashcards[i].back,
        category,
        difficulty,
        language,
        tags: flashcards[i].tags,
        sdgTargets: flashcards[i].sdgTargets,
        creator: req.user._id,
        flashcardSet: flashcardSet._id,
        order: i,
        aiGenerated: true,
        aiModel: 'gpt-4',
        aiConfidence: 0.8
      });

      const savedFlashcard = await flashcard.save();
      createdFlashcards.push(savedFlashcard);
    }

    // Update flashcard set with total cards
    flashcardSet.totalCards = createdFlashcards.length;
    await flashcardSet.save();

    // Update user usage statistics
    await req.user.updateUsage('flashcardSetsCreated');
    await req.user.updateUsage('flashcardsGenerated', createdFlashcards.length);

    // Update SDG impact
    const sdgCounts = {};
    sdgTargets.forEach(sdg => {
      sdgCounts[sdg] = (sdgCounts[sdg] || 0) + 1;
    });

    Object.keys(sdgCounts).forEach(sdg => {
      const sdgKey = `sdg${sdg}Contributions`;
      req.user.sdgImpact[sdgKey] += sdgCounts[sdg];
    });
    await req.user.calculateSDGImpact();

    res.status(201).json({
      success: true,
      message: 'Flashcards generated successfully',
      data: {
        flashcardSet: {
          id: flashcardSet._id,
          title: flashcardSet.title,
          description: flashcardSet.description,
          totalCards: flashcardSet.totalCards,
          category: flashcardSet.category,
          difficulty: flashcardSet.difficulty,
          language: flashcardSet.language,
          sdgTargets: flashcardSet.sdgTargets,
          estimatedStudyTime: flashcardSet.estimatedStudyTime,
          learningObjectives: flashcardSet.learningObjectives,
          tags: flashcardSet.tags
        },
        flashcards: createdFlashcards.map(card => ({
          id: card._id,
          title: card.title,
          front: card.front,
          back: card.back,
          tags: card.tags,
          sdgTargets: card.sdgTargets,
          order: card.order
        })),
        usage: {
          setsCreated: req.user.usage.flashcardSetsCreated,
          cardsGenerated: req.user.usage.flashcardsGenerated
        }
      }
    });
  } catch (error) {
    console.error('Generate from text error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to generate flashcards'
    });
  }
});

// Generate flashcards from topic
router.post('/generate-from-topic', authenticateToken, checkUsageLimits, async (req, res) => {
  try {
    // Validate input
    const { error, value } = generateFromTopicSchema.validate(req.body);
    if (error) {
      return res.status(400).json({
        success: false,
        message: 'Validation error',
        errors: error.details.map(detail => detail.message)
      });
    }

    const {
      topic,
      category,
      difficulty,
      language,
      count,
      sdgTargets,
      learningStyle
    } = value;

    // Generate flashcards using AI
    const flashcards = await aiService.generateFlashcardsFromTopic(topic, {
      category,
      difficulty,
      language,
      count,
      sdgTargets,
      learningStyle
    });

    // Generate set metadata
    const setMetadata = await aiService.generateSetMetadata(topic, {
      category,
      difficulty,
      language,
      sdgTargets
    });

    // Create flashcard set
    const flashcardSet = new FlashcardSet({
      title: setMetadata.title,
      description: setMetadata.description,
      category,
      difficulty,
      language,
      sdgTargets: sdgTargets.map(sdg => ({
        sdg,
        target: `${sdg}.1`,
        description: `SDG ${sdg} target`
      })),
      creator: req.user._id,
      totalCards: flashcards.length,
      estimatedStudyTime: setMetadata.estimatedStudyTime,
      learningObjectives: setMetadata.learningObjectives,
      prerequisites: setMetadata.prerequisites,
      tags: setMetadata.tags,
      aiGenerated: true,
      aiModel: 'gpt-4',
      aiConfidence: 0.8
    });

    await flashcardSet.save();

    // Create flashcards
    const createdFlashcards = [];
    for (let i = 0; i < flashcards.length; i++) {
      const flashcard = new Flashcard({
        title: flashcards[i].title,
        front: flashcards[i].front,
        back: flashcards[i].back,
        category,
        difficulty,
        language,
        tags: flashcards[i].tags,
        sdgTargets: flashcards[i].sdgTargets,
        creator: req.user._id,
        flashcardSet: flashcardSet._id,
        order: i,
        aiGenerated: true,
        aiModel: 'gpt-4',
        aiConfidence: 0.8
      });

      const savedFlashcard = await flashcard.save();
      createdFlashcards.push(savedFlashcard);
    }

    // Update flashcard set with total cards
    flashcardSet.totalCards = createdFlashcards.length;
    await flashcardSet.save();

    // Update user usage statistics
    await req.user.updateUsage('flashcardSetsCreated');
    await req.user.updateUsage('flashcardsGenerated', createdFlashcards.length);

    // Update SDG impact
    const sdgCounts = {};
    sdgTargets.forEach(sdg => {
      sdgCounts[sdg] = (sdgCounts[sdg] || 0) + 1;
    });

    Object.keys(sdgCounts).forEach(sdg => {
      const sdgKey = `sdg${sdg}Contributions`;
      req.user.sdgImpact[sdgKey] += sdgCounts[sdg];
    });
    await req.user.calculateSDGImpact();

    res.status(201).json({
      success: true,
      message: 'Flashcards generated successfully',
      data: {
        flashcardSet: {
          id: flashcardSet._id,
          title: flashcardSet.title,
          description: flashcardSet.description,
          totalCards: flashcardSet.totalCards,
          category: flashcardSet.category,
          difficulty: flashcardSet.difficulty,
          language: flashcardSet.language,
          sdgTargets: flashcardSet.sdgTargets,
          estimatedStudyTime: flashcardSet.estimatedStudyTime,
          learningObjectives: flashcardSet.learningObjectives,
          tags: flashcardSet.tags
        },
        flashcards: createdFlashcards.map(card => ({
          id: card._id,
          title: card.title,
          front: card.front,
          back: card.back,
          tags: card.tags,
          sdgTargets: card.sdgTargets,
          order: card.order
        })),
        usage: {
          setsCreated: req.user.usage.flashcardSetsCreated,
          cardsGenerated: req.user.usage.flashcardsGenerated
        }
      }
    });
  } catch (error) {
    console.error('Generate from topic error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to generate flashcards'
    });
  }
});

// Translate flashcards
router.post('/translate', authenticateToken, async (req, res) => {
  try {
    // Validate input
    const { error, value } = translateSchema.validate(req.body);
    if (error) {
      return res.status(400).json({
        success: false,
        message: 'Validation error',
        errors: error.details.map(detail => detail.message)
      });
    }

    const { flashcardIds, targetLanguage } = value;

    // Get flashcards
    const flashcards = await Flashcard.find({
      _id: { $in: flashcardIds },
      creator: req.user._id
    });

    if (flashcards.length === 0) {
      return res.status(404).json({
        success: false,
        message: 'No flashcards found'
      });
    }

    // Prepare flashcards for translation
    const flashcardData = flashcards.map(card => ({
      front: card.front,
      back: card.back,
      title: card.title
    }));

    // Translate flashcards
    const translatedFlashcards = await aiService.translateFlashcards(flashcardData, targetLanguage);

    // Update flashcards with translations
    const updatedFlashcards = [];
    for (let i = 0; i < flashcards.length; i++) {
      const flashcard = flashcards[i];
      const translation = translatedFlashcards[i];

      // Add or update translation
      const existingTranslationIndex = flashcard.translations.findIndex(
        t => t.language === targetLanguage
      );

      if (existingTranslationIndex >= 0) {
        flashcard.translations[existingTranslationIndex] = {
          language: targetLanguage,
          front: translation.front,
          back: translation.back,
          title: translation.title
        };
      } else {
        flashcard.translations.push({
          language: targetLanguage,
          front: translation.front,
          back: translation.back,
          title: translation.title
        });
      }

      await flashcard.save();
      updatedFlashcards.push(flashcard);
    }

    res.json({
      success: true,
      message: 'Flashcards translated successfully',
      data: {
        flashcards: updatedFlashcards.map(card => ({
          id: card._id,
          title: card.title,
          front: card.front,
          back: card.back,
          translations: card.translations
        }))
      }
    });
  } catch (error) {
    console.error('Translate flashcards error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to translate flashcards'
    });
  }
});

// Generate alternative explanations
router.post('/alternative-explanations/:flashcardId', authenticateToken, async (req, res) => {
  try {
    const { flashcardId } = req.params;
    const { count = 3 } = req.body;

    // Get flashcard
    const flashcard = await Flashcard.findOne({
      _id: flashcardId,
      creator: req.user._id
    });

    if (!flashcard) {
      return res.status(404).json({
        success: false,
        message: 'Flashcard not found'
      });
    }

    // Generate alternative explanations
    const alternatives = await aiService.generateAlternativeExplanations(flashcard, count);

    res.json({
      success: true,
      message: 'Alternative explanations generated successfully',
      data: {
        flashcardId: flashcard._id,
        alternatives
      }
    });
  } catch (error) {
    console.error('Generate alternatives error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to generate alternative explanations'
    });
  }
});

// Get AI generation statistics
router.get('/stats', authenticateToken, async (req, res) => {
  try {
    const user = await User.findById(req.user._id);

    // Get AI-generated content statistics
    const aiGeneratedSets = await FlashcardSet.countDocuments({
      creator: req.user._id,
      aiGenerated: true
    });

    const aiGeneratedCards = await Flashcard.countDocuments({
      creator: req.user._id,
      aiGenerated: true
    });

    const totalSets = await FlashcardSet.countDocuments({
      creator: req.user._id
    });

    const totalCards = await Flashcard.countDocuments({
      creator: req.user._id
    });

    res.json({
      success: true,
      data: {
        aiGenerated: {
          sets: aiGeneratedSets,
          cards: aiGeneratedCards,
          percentage: totalSets > 0 ? (aiGeneratedSets / totalSets) * 100 : 0
        },
        total: {
          sets: totalSets,
          cards: totalCards
        },
        usage: user.usage,
        sdgImpact: user.sdgImpact
      }
    });
  } catch (error) {
    console.error('Get AI stats error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to get AI statistics'
    });
  }
});

// Get SDG-specific recommendations
router.get('/recommendations/sdg/:sdgNumber', authenticateToken, async (req, res) => {
  try {
    const { sdgNumber } = req.params;
    const { limit = 10 } = req.query;

    if (![2, 3, 4].includes(parseInt(sdgNumber))) {
      return res.status(400).json({
        success: false,
        message: 'Invalid SDG number. Must be 2, 3, or 4.'
      });
    }

    // Get popular flashcard sets for this SDG
    const popularSets = await FlashcardSet.find({
      'sdgTargets.sdg': parseInt(sdgNumber),
      isPublic: true
    })
    .sort({ 'usage.timesStudied': -1 })
    .limit(parseInt(limit))
    .populate('creator', 'username firstName lastName');

    // Get trending topics for this SDG
    const trendingTopics = await Flashcard.aggregate([
      {
        $match: {
          'sdgTargets.sdg': parseInt(sdgNumber),
          isPublic: true
        }
      },
      {
        $unwind: '$tags'
      },
      {
        $group: {
          _id: '$tags',
          count: { $sum: 1 }
        }
      },
      {
        $sort: { count: -1 }
      },
      {
        $limit: 10
      }
    ]);

    res.json({
      success: true,
      data: {
        sdgNumber: parseInt(sdgNumber),
        popularSets: popularSets.map(set => ({
          id: set._id,
          title: set.title,
          description: set.description,
          totalCards: set.totalCards,
          difficulty: set.difficulty,
          language: set.language,
          usage: set.usage,
          creator: set.creator
        })),
        trendingTopics: trendingTopics.map(topic => ({
          tag: topic._id,
          count: topic.count
        }))
      }
    });
  } catch (error) {
    console.error('Get SDG recommendations error:', error);
    res.status(500).json({
      success: false,
      message: 'Failed to get SDG recommendations'
    });
  }
});

module.exports = router;
