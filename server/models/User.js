const mongoose = require('mongoose');
const bcrypt = require('bcryptjs');

const userSchema = new mongoose.Schema({
  // Basic Information
  username: {
    type: String,
    required: true,
    unique: true,
    trim: true,
    minlength: 3,
    maxlength: 30
  },
  email: {
    type: String,
    required: true,
    unique: true,
    lowercase: true,
    trim: true
  },
  password: {
    type: String,
    required: true,
    minlength: 6
  },
  firstName: {
    type: String,
    required: true,
    trim: true
  },
  lastName: {
    type: String,
    required: true,
    trim: true
  },
  
  // Profile Information
  avatar: {
    type: String,
    default: null
  },
  bio: {
    type: String,
    maxlength: 500,
    default: ''
  },
  location: {
    type: String,
    default: ''
  },
  language: {
    type: String,
    default: 'en',
    enum: ['en', 'es', 'fr', 'pt', 'ar', 'hi', 'zh', 'sw']
  },
  
  // Learning Preferences
  learningStyle: {
    type: String,
    enum: ['visual', 'auditory', 'kinesthetic', 'reading'],
    default: 'visual'
  },
  difficultyLevel: {
    type: String,
    enum: ['beginner', 'intermediate', 'advanced'],
    default: 'beginner'
  },
  interests: [{
    type: String,
    enum: ['agriculture', 'health', 'nutrition', 'education', 'technology', 'environment']
  }],
  
  // Subscription & Billing
  subscription: {
    plan: {
      type: String,
      enum: ['free', 'premium', 'enterprise'],
      default: 'free'
    },
    status: {
      type: String,
      enum: ['active', 'inactive', 'cancelled', 'expired'],
      default: 'active'
    },
    startDate: {
      type: Date,
      default: Date.now
    },
    endDate: {
      type: Date
    },
    stripeCustomerId: String,
    stripeSubscriptionId: String
  },
  
  // Usage Tracking
  usage: {
    flashcardSetsCreated: {
      type: Number,
      default: 0
    },
    flashcardsGenerated: {
      type: Number,
      default: 0
    },
    studySessions: {
      type: Number,
      default: 0
    },
    totalStudyTime: {
      type: Number,
      default: 0 // in minutes
    }
  },
  
  // Progress & Analytics
  progress: {
    totalCardsStudied: {
      type: Number,
      default: 0
    },
    correctAnswers: {
      type: Number,
      default: 0
    },
    accuracyRate: {
      type: Number,
      default: 0
    },
    streakDays: {
      type: Number,
      default: 0
    },
    lastStudyDate: {
      type: Date
    }
  },
  
  // Community & Social
  isCommunityLeader: {
    type: Boolean,
    default: false
  },
  communityRole: {
    type: String,
    enum: ['learner', 'educator', 'moderator', 'admin'],
    default: 'learner'
  },
  followers: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }],
  following: [{
    type: mongoose.Schema.Types.ObjectId,
    ref: 'User'
  }],
  
  // Settings
  settings: {
    emailNotifications: {
      type: Boolean,
      default: true
    },
    pushNotifications: {
      type: Boolean,
      default: true
    },
    privacyLevel: {
      type: String,
      enum: ['public', 'private', 'friends'],
      default: 'public'
    },
    autoSave: {
      type: Boolean,
      default: true
    }
  },
  
  // Verification & Security
  isEmailVerified: {
    type: Boolean,
    default: false
  },
  emailVerificationToken: String,
  emailVerificationExpires: Date,
  passwordResetToken: String,
  passwordResetExpires: Date,
  lastLogin: {
    type: Date,
    default: Date.now
  },
  
  // SDG Impact Tracking
  sdgImpact: {
    sdg2Contributions: {
      type: Number,
      default: 0
    },
    sdg3Contributions: {
      type: Number,
      default: 0
    },
    sdg4Contributions: {
      type: Number,
      default: 0
    },
    totalImpact: {
      type: Number,
      default: 0
    }
  }
}, {
  timestamps: true
});

// Indexes for better query performance
userSchema.index({ email: 1 });
userSchema.index({ username: 1 });
userSchema.index({ 'subscription.plan': 1 });
userSchema.index({ interests: 1 });
userSchema.index({ language: 1 });

// Virtual for full name
userSchema.virtual('fullName').get(function() {
  return `${this.firstName} ${this.lastName}`;
});

// Virtual for subscription status
userSchema.virtual('isPremium').get(function() {
  return this.subscription.plan === 'premium' && this.subscription.status === 'active';
});

// Pre-save middleware to hash password
userSchema.pre('save', async function(next) {
  if (!this.isModified('password')) return next();
  
  try {
    const salt = await bcrypt.genSalt(12);
    this.password = await bcrypt.hash(this.password, salt);
    next();
  } catch (error) {
    next(error);
  }
});

// Method to compare password
userSchema.methods.comparePassword = async function(candidatePassword) {
  return await bcrypt.compare(candidatePassword, this.password);
};

// Method to update usage statistics
userSchema.methods.updateUsage = function(type, count = 1) {
  switch (type) {
    case 'flashcardSetsCreated':
      this.usage.flashcardSetsCreated += count;
      break;
    case 'flashcardsGenerated':
      this.usage.flashcardsGenerated += count;
      break;
    case 'studySessions':
      this.usage.studySessions += count;
      break;
    case 'studyTime':
      this.usage.totalStudyTime += count;
      break;
  }
  return this.save();
};

// Method to update progress
userSchema.methods.updateProgress = function(correctAnswers, totalAnswers) {
  this.progress.totalCardsStudied += totalAnswers;
  this.progress.correctAnswers += correctAnswers;
  this.progress.accuracyRate = (this.progress.correctAnswers / this.progress.totalCardsStudied) * 100;
  this.progress.lastStudyDate = new Date();
  return this.save();
};

// Method to calculate SDG impact
userSchema.methods.calculateSDGImpact = function() {
  this.sdgImpact.totalImpact = 
    this.sdgImpact.sdg2Contributions + 
    this.sdgImpact.sdg3Contributions + 
    this.sdgImpact.sdg4Contributions;
  return this.save();
};

// Static method to find users by interests
userSchema.statics.findByInterests = function(interests) {
  return this.find({ interests: { $in: interests } });
};

// Static method to find community leaders
userSchema.statics.findCommunityLeaders = function() {
  return this.find({ isCommunityLeader: true });
};

module.exports = mongoose.model('User', userSchema);
