const mongoose = require('mongoose');

const flashcardSetSchema = new mongoose.Schema({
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
  
  // Cover Image
  coverImage: {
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
    title: String,
    description: String
  }],
  
  // Creator Information
  creator: {
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User',
    required: true
  },
  collaborators: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    role: {
      type: String,
      enum: ['editor', 'contributor', 'reviewer'],
      default: 'contributor'
    },
    addedAt: {
      type: Date,
      default: Date.now
    }
  }],
  
  // Visibility & Access
  isPublic: {
    type: Boolean,
    default: true
  },
  isVerified: {
    type: Boolean,
    default: false
  },
  accessLevel: {
    type: String,
    enum: ['public', 'private', 'shared', 'community'],
    default: 'public'
  },
  sharedWith: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    permission: {
      type: String,
      enum: ['view', 'edit', 'admin'],
      default: 'view'
    }
  }],
  
  // Content Information
  totalCards: {
    type: Number,
    default: 0
  },
  estimatedStudyTime: {
    type: Number,
    default: 0 // in minutes
  },
  prerequisites: [{
    type: String,
    trim: true
  }],
  learningObjectives: [{
    type: String,
    trim: true
  }],
  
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
    uniqueStudiers: {
      type: Number,
      default: 0
    },
    averageCompletionRate: {
      type: Number,
      default: 0
    },
    averageStudyTime: {
      type: Number,
      default: 0 // in minutes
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
  reviews: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    rating: {
      type: Number,
      min: 1,
      max: 5,
      required: true
    },
    comment: {
      type: String,
      trim: true,
      maxlength: 1000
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
  
  // Study Progress Tracking
  studyProgress: [{
    user: {
      type: mongoose.Schema.Types.ObjectId,
      ref: 'User'
    },
    cardsCompleted: {
      type: Number,
      default: 0
    },
    correctAnswers: {
      type: Number,
      default: 0
    },
    totalStudyTime: {
      type: Number,
      default: 0 // in minutes
    },
    lastStudied: {
      type: Date,
      default: Date.now
    },
    isCompleted: {
      type: Boolean,
      default: false
    }
  }],
  
  // Gamification
  badges: [{
    name: {
      type: String,
      trim: true
    },
    description: {
      type: String,
      trim: true
    },
    icon: {
      type: String,
      default: null
    },
    criteria: {
      type: String,
      trim: true
    }
  }],
  
  // Export & Sharing
  exportFormats: [{
    type: String,
    enum: ['pdf', 'csv', 'json', 'anki']
  }],
  isDownloadable: {
    type: Boolean,
    default: true
  },
  downloadCount: {
    type: Number,
    default: 0
  },
  
  // Version Control
  version: {
    type: Number,
    default: 1
  },
  previousVersions: [{
    title: String,
    description: String,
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
flashcardSetSchema.index({ category: 1 });
flashcardSetSchema.index({ 'sdgTargets.sdg': 1 });
flashcardSetSchema.index({ language: 1 });
flashcardSetSchema.index({ difficulty: 1 });
flashcardSetSchema.index({ creator: 1 });
flashcardSetSchema.index({ isPublic: 1, isVerified: 1 });
flashcardSetSchema.index({ tags: 1 });

// Virtual for average rating
flashcardSetSchema.virtual('averageRating').get(function() {
  if (this.reviews.length === 0) return 0;
  const totalRating = this.reviews.reduce((sum, review) => sum + review.rating, 0);
  return totalRating / this.reviews.length;
});

// Virtual for like ratio
flashcardSetSchema.virtual('likeRatio').get(function() {
  const total = this.likes.length + this.dislikes.length;
  return total > 0 ? (this.likes.length / total) * 100 : 0;
});

// Virtual for completion rate
flashcardSetSchema.virtual('completionRate').get(function() {
  if (this.studyProgress.length === 0) return 0;
  const completed = this.studyProgress.filter(progress => progress.isCompleted).length;
  return (completed / this.studyProgress.length) * 100;
});

// Method to update usage statistics
flashcardSetSchema.methods.updateUsage = function(userId, studyTime) {
  this.usage.timesStudied += 1;
  this.usage.lastStudied = new Date();
  
  // Update unique studiers
  const existingProgress = this.studyProgress.find(p => p.user.toString() === userId.toString());
  if (!existingProgress) {
    this.usage.uniqueStudiers += 1;
  }
  
  // Update average study time
  const totalTime = this.usage.averageStudyTime * (this.usage.timesStudied - 1) + studyTime;
  this.usage.averageStudyTime = totalTime / this.usage.timesStudied;
  
  return this.save();
};

// Method to add collaborator
flashcardSetSchema.methods.addCollaborator = function(userId, role = 'contributor') {
  const existingCollaborator = this.collaborators.find(c => c.user.toString() === userId.toString());
  if (!existingCollaborator) {
    this.collaborators.push({
      user: userId,
      role: role
    });
  }
  return this.save();
};

// Method to update study progress
flashcardSetSchema.methods.updateStudyProgress = function(userId, cardsCompleted, correctAnswers, studyTime) {
  let progress = this.studyProgress.find(p => p.user.toString() === userId.toString());
  
  if (!progress) {
    progress = {
      user: userId,
      cardsCompleted: 0,
      correctAnswers: 0,
      totalStudyTime: 0,
      lastStudied: new Date(),
      isCompleted: false
    };
    this.studyProgress.push(progress);
  }
  
  progress.cardsCompleted = cardsCompleted;
  progress.correctAnswers = correctAnswers;
  progress.totalStudyTime += studyTime;
  progress.lastStudied = new Date();
  progress.isCompleted = cardsCompleted >= this.totalCards;
  
  return this.save();
};

// Method to add review
flashcardSetSchema.methods.addReview = function(userId, rating, comment) {
  // Remove existing review by same user
  this.reviews = this.reviews.filter(review => review.user.toString() !== userId.toString());
  
  this.reviews.push({
    user: userId,
    rating: rating,
    comment: comment
  });
  
  return this.save();
};

// Static method to find sets by SDG
flashcardSetSchema.statics.findBySDG = function(sdgNumber) {
  return this.find({ 'sdgTargets.sdg': sdgNumber });
};

// Static method to find popular sets
flashcardSetSchema.statics.findPopular = function(limit = 10) {
  return this.find({ isPublic: true })
    .sort({ 'usage.timesStudied': -1 })
    .limit(limit);
};

// Static method to find sets by creator
flashcardSetSchema.statics.findByCreator = function(creatorId) {
  return this.find({ creator: creatorId });
};

module.exports = mongoose.model('FlashcardSet', flashcardSetSchema);
