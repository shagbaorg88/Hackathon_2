const mongoose = require('mongoose');

const flashcardSchema = new mongoose.Schema({
  // Basic Information
  title: {
    type: String,
    required: true,
    trim: true,
    maxlength: 200
  },
  description: {
    type: String,
    trim: true,
    maxlength: 1000
  },
  
  // Content
  front: {
    type: String,
    required: true,
    trim: true
  },
  back: {
    type: String,
    required: true,
    trim: true
  },
  
  // Media Content
  frontImage: {
    type: String,
    default: null
  },
  backImage: {
    type: String,
    default: null
  },
  audioUrl: {
    type: String,
    default: null
  },
  
  // Categorization
  category: {
    type: String,
    required: true,
    enum: ['agriculture', 'health', 'nutrition', 'education', 'general']
  },
  subcategory: {
    type: String,
    trim: true
  },
  tags: [{
    type: String,
    trim: true
  }],
  
  // SDG Classification
  sdgTargets: [{
    sdg: {
      type: Number,
      enum: [2, 3, 4],
      required: true
    },
    target: {
      type: String,
      trim: true
    },
    description: {
      type: String,
      trim: true
    }
  }],
  
  // Difficulty & Learning Level
  difficulty: {
    type: String,
    enum: ['beginner', 'intermediate', 'advanced'],
    default: 'beginner'
  },
  learningLevel: {
    type: String,
    enum: ['primary', 'secondary', 'tertiary', 'adult'],
    default: 'primary'
  },
  
  // Language & Localization
  language: {
    type: String,
    required: true,
    default: 'en',
    enum: ['en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw']
  },
  translations: [{
    language: {
      type: String,
      enum: ['en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw']
    },
    front: String,
    back: String,
    title: String
  }],
  
  // Creator Information
  creator: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  isPublic: {
    type: Boolean,
    default: true
  },
  isVerified: {
    type: Boolean,
    default: false
  },
  
  // Flashcard Set Information
  flashcardSet: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'FlashcardSet',
    required: true
  },
  order: {
    type: Number,
    default: 0
  },
  
  // AI Generation Metadata
  aiGenerated: {
    type: Boolean,
    default: false
  },
  aiModel: {
    type: String,
    default: null
  },
  aiPrompt: {
    type: String,
    default: null
  },
  aiConfidence: {
    type: Number,
    min: 0,
    max: 1,
    default: null
  },
  
  // Usage Statistics
  usage: {
    timesStudied: {
      type: Number,
      default: 0
    },
    correctAnswers: {
      type: Number,
      default: 0
    },
    incorrectAnswers: {
      type: Number,
      default: 0
    },
    averageResponseTime: {
      type: Number,
      default: 0 // in seconds
    },
    lastStudied: {
      type: Date
    }
  },
  
  // Community Features
  likes: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }],
  dislikes: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }],
  comments: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    text: {
      type: String,
      trim: true,
      maxlength: 500
    },
    createdAt: {
      type: Date,
      default: Date.now
    }
  }],
  
  // Quality & Moderation
  qualityScore: {
    type: Number,
    min: 0,
    max: 10,
    default: 5
  },
  reportCount: {
    type: Number,
    default: 0
  },
  isFlagged: {
    type: Boolean,
    default: false
  },
  moderationStatus: {
    type: String,
    enum: ['pending', 'approved', 'rejected', 'flagged'],
    default: 'pending'
  },
  
  // Accessibility
  accessibility: {
    hasAltText: {
      type: Boolean,
      default: false
    },
    altText: {
      type: String,
      trim: true
    },
    isScreenReaderFriendly: {
      type: Boolean,
      default: true
    },
    hasHighContrast: {
      type: Boolean,
      default: false
    }
  },
  
  // Version Control
  version: {
    type: Number,
    default: 1
  },
  previousVersions: [{
    front: String,
    back: String,
    modifiedAt: {
      type: Date,
      default: Date.now
    },
    modifiedBy: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    }
  }]
}, {
  timestamps: true
});

// Indexes for better query performance
flashcardSchema.index({ category: 1 });
flashcardSchema.index({ 'sdgTargets.sdg': 1 });
flashcardSchema.index({ language: 1 });
flashcardSchema.index({ difficulty: 1 });
flashcardSchema.index({ creator: 1 });
flashcardSchema.index({ flashcardSet: 1 });
flashcardSchema.index({ tags: 1 });
flashcardSchema.index({ isPublic: 1, isVerified: 1 });

// Virtual for accuracy rate
flashcardSchema.virtual('accuracyRate').get(function() {
  const total = this.usage.correctAnswers + this.usage.incorrectAnswers;
  return total > 0 ? (this.usage.correctAnswers / total) * 100 : 0;
});

// Virtual for like ratio
flashcardSchema.virtual('likeRatio').get(function() {
  const total = this.likes.length + this.dislikes.length;
  return total > 0 ? (this.likes.length / total) * 100 : 0;
});

// Method to update usage statistics
flashcardSchema.methods.updateUsage = function(isCorrect, responseTime) {
  this.usage.timesStudied += 1;
  if (isCorrect) {
    this.usage.correctAnswers += 1;
  } else {
    this.usage.incorrectAnswers += 1;
  }
  
  // Update average response time
  const totalTime = this.usage.averageResponseTime * (this.usage.timesStudied - 1) + responseTime;
  this.usage.averageResponseTime = totalTime / this.usage.timesStudied;
  
  this.usage.lastStudied = new Date();
  return this.save();
};

// Method to add comment
flashcardSchema.methods.addComment = function(userId, text) {
  this.comments.push({
    user: userId,
    text: text
  });
  return this.save();
};

// Method to like/dislike
flashcardSchema.methods.toggleLike = function(userId, isLike) {
  const likeIndex = this.likes.indexOf(userId);
  const dislikeIndex = this.dislikes.indexOf(userId);
  
  if (isLike) {
    if (likeIndex === -1) {
      this.likes.push(userId);
    } else {
      this.likes.splice(likeIndex, 1);
    }
    if (dislikeIndex !== -1) {
      this.dislikes.splice(dislikeIndex, 1);
    }
  } else {
    if (dislikeIndex === -1) {
      this.dislikes.push(userId);
    } else {
      this.dislikes.splice(dislikeIndex, 1);
    }
    if (likeIndex !== -1) {
      this.likes.splice(likeIndex, 1);
    }
  }
  
  return this.save();
};

// Method to create new version
flashcardSchema.methods.createVersion = function(newFront, newBack, userId) {
  this.previousVersions.push({
    front: this.front,
    back: this.back,
    modifiedAt: new Date(),
    modifiedBy: userId
  });
  
  this.front = newFront;
  this.back = newBack;
  this.version += 1;
  
  return this.save();
};

// Static method to find flashcards by SDG
flashcardSchema.statics.findBySDG = function(sdgNumber) {
  return this.find({ 'sdgTargets.sdg': sdgNumber });
};

// Static method to find flashcards by category and difficulty
flashcardSchema.statics.findByCategoryAndDifficulty = function(category, difficulty) {
  return this.find({ category, difficulty });
};

// Static method to find popular flashcards
flashcardSchema.statics.findPopular = function(limit = 10) {
  return this.find({ isPublic: true })
    .sort({ 'usage.timesStudied': -1 })
    .limit(limit);
};

module.exports = mongoose.model('Flashcard', flashcardSchema);
