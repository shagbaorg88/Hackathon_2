const jwt = require('jsonwebtoken');
const User = require('../models/User');

// Middleware to verify JWT token
const authenticateToken = async (req, res, next) => {
  try {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1]; // Bearer TOKEN

    if (!token) {
      return res.status(401).json({
        success: false,
        message: 'Access token required'
      });
    }

    const decoded = jwt.verify(token, process.env.JWT_SECRET);
    const user = await User.findById(decoded.userId).select('-password');

    if (!user) {
      return res.status(401).json({
        success: false,
        message: 'Invalid token - user not found'
      });
    }

    // Check if user account is active
    if (user.subscription.status === 'inactive' || user.subscription.status === 'expired') {
      return res.status(403).json({
        success: false,
        message: 'Account is inactive. Please renew your subscription.'
      });
    }

    req.user = user;
    next();
  } catch (error) {
    if (error.name === 'JsonWebTokenError') {
      return res.status(401).json({
        success: false,
        message: 'Invalid token'
      });
    }
    if (error.name === 'TokenExpiredError') {
      return res.status(401).json({
        success: false,
        message: 'Token expired'
      });
    }
    
    console.error('Auth middleware error:', error);
    return res.status(500).json({
      success: false,
      message: 'Authentication error'
    });
  }
};

// Middleware to check if user is premium
const requirePremium = async (req, res, next) => {
  try {
    if (!req.user) {
      return res.status(401).json({
        success: false,
        message: 'Authentication required'
      });
    }

    if (req.user.subscription.plan !== 'premium' && req.user.subscription.plan !== 'enterprise') {
      return res.status(403).json({
        success: false,
        message: 'Premium subscription required for this feature'
      });
    }

    next();
  } catch (error) {
    console.error('Premium middleware error:', error);
    return res.status(500).json({
      success: false,
      message: 'Authorization error'
    });
  }
};

// Middleware to check if user is admin
const requireAdmin = async (req, res, next) => {
  try {
    if (!req.user) {
      return res.status(401).json({
        success: false,
        message: 'Authentication required'
      });
    }

    if (req.user.communityRole !== 'admin') {
      return res.status(403).json({
        success: false,
        message: 'Admin access required'
      });
    }

    next();
  } catch (error) {
    console.error('Admin middleware error:', error);
    return res.status(500).json({
      success: false,
      message: 'Authorization error'
    });
  }
};

// Middleware to check if user is community leader
const requireCommunityLeader = async (req, res, next) => {
  try {
    if (!req.user) {
      return res.status(401).json({
        success: false,
        message: 'Authentication required'
      });
    }

    if (!req.user.isCommunityLeader && req.user.communityRole !== 'admin') {
      return res.status(403).json({
        success: false,
        message: 'Community leader access required'
      });
    }

    next();
  } catch (error) {
    console.error('Community leader middleware error:', error);
    return res.status(500).json({
      success: false,
      message: 'Authorization error'
    });
  }
};

// Middleware to check usage limits for free users
const checkUsageLimits = async (req, res, next) => {
  try {
    if (!req.user) {
      return res.status(401).json({
        success: false,
        message: 'Authentication required'
      });
    }

    // Skip limits for premium users
    if (req.user.subscription.plan === 'premium' || req.user.subscription.plan === 'enterprise') {
      return next();
    }

    // Check monthly limits for free users
    const currentMonth = new Date().getMonth();
    const currentYear = new Date().getFullYear();
    const userCreatedMonth = req.user.createdAt.getMonth();
    const userCreatedYear = req.user.createdAt.getFullYear();

    // If user was created this month, check their usage
    if (currentMonth === userCreatedMonth && currentYear === userCreatedYear) {
      const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
      const daysElapsed = new Date().getDate();
      const maxSetsThisMonth = Math.ceil((5 * daysElapsed) / daysInMonth); // 5 sets per month

      if (req.user.usage.flashcardSetsCreated >= maxSetsThisMonth) {
        return res.status(429).json({
          success: false,
          message: 'Monthly limit reached. Upgrade to premium for unlimited flashcard generation.',
          limit: maxSetsThisMonth,
          used: req.user.usage.flashcardSetsCreated
        });
      }
    } else {
      // New month, reset counter
      if (req.user.usage.flashcardSetsCreated >= 5) {
        return res.status(429).json({
          success: false,
          message: 'Monthly limit reached. Upgrade to premium for unlimited flashcard generation.',
          limit: 5,
          used: req.user.usage.flashcardSetsCreated
        });
      }
    }

    next();
  } catch (error) {
    console.error('Usage limits middleware error:', error);
    return res.status(500).json({
      success: false,
      message: 'Usage check error'
    });
  }
};

// Optional authentication middleware
const optionalAuth = async (req, res, next) => {
  try {
    const authHeader = req.headers['authorization'];
    const token = authHeader && authHeader.split(' ')[1];

    if (token) {
      const decoded = jwt.verify(token, process.env.JWT_SECRET);
      const user = await User.findById(decoded.userId).select('-password');
      
      if (user && user.subscription.status === 'active') {
        req.user = user;
      }
    }

    next();
  } catch (error) {
    // Continue without authentication if token is invalid
    next();
  }
};

// Generate JWT token
const generateToken = (userId) => {
  return jwt.sign(
    { userId },
    process.env.JWT_SECRET,
    { expiresIn: '7d' }
  );
};

// Generate refresh token
const generateRefreshToken = (userId) => {
  return jwt.sign(
    { userId, type: 'refresh' },
    process.env.JWT_REFRESH_SECRET || process.env.JWT_SECRET,
    { expiresIn: '30d' }
  );
};

module.exports = {
  authenticateToken,
  requirePremium,
  requireAdmin,
  requireCommunityLeader,
  checkUsageLimits,
  optionalAuth,
  generateToken,
  generateRefreshToken
};
