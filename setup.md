# AI Flashcard Generator - Setup Guide

## 🌍 Project Overview

This AI-powered Flashcard Generator addresses three critical Sustainable Development Goals (SDGs):
- **SDG 2: Zero Hunger** - Agricultural knowledge and food security
- **SDG 3: Good Health & Well-being** - Health and nutrition education  
- **SDG 4: Quality Education** - Accessible, personalized learning

## 🚀 Quick Start

### Prerequisites

- Node.js (v16 or higher)
- MongoDB (v4.4 or higher)
- OpenAI API key
- Git

### 1. Clone the Repository

```bash
git clone <repository-url>
cd ai-flashcard-generator
```

### 2. Install Dependencies

```bash
# Install backend dependencies
npm install

# Install frontend dependencies
cd client
npm install
cd ..
```

### 3. Environment Configuration

1. Copy the environment template:
```bash
cp env.example .env
```

2. Update `.env` with your configuration:
```env
# Server Configuration
NODE_ENV=development
PORT=5000
CLIENT_URL=http://localhost:3000

# Database Configuration
MONGODB_URI=mongodb://localhost:27017/flashcard-generator

# JWT Configuration
JWT_SECRET=your-super-secret-jwt-key-here
JWT_REFRESH_SECRET=your-super-secret-refresh-key-here

# OpenAI Configuration
OPENAI_API_KEY=your-openai-api-key-here

# Optional: Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASS=your-email-password
EMAIL_FROM=noreply@flashcardgenerator.com

# Optional: Stripe Configuration (for payments)
STRIPE_SECRET_KEY=sk_test_your-stripe-secret-key
STRIPE_PUBLISHABLE_KEY=pk_test_your-stripe-publishable-key
```

### 4. Start the Application

```bash
# Start both backend and frontend
npm run dev

# Or start them separately:
# Backend only
npm run server

# Frontend only
npm run client
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:5000

## 🏗️ Project Structure

```
ai-flashcard-generator/
├── server/                 # Backend API
│   ├── config/            # Database and app configuration
│   ├── middleware/        # Authentication and validation
│   ├── models/           # MongoDB schemas
│   ├── routes/           # API endpoints
│   ├── services/         # Business logic (AI, etc.)
│   └── index.js          # Server entry point
├── client/               # React frontend
│   ├── src/
│   │   ├── components/   # Reusable UI components
│   │   ├── contexts/     # React contexts
│   │   ├── hooks/        # Custom React hooks
│   │   ├── pages/        # Page components
│   │   ├── services/     # API calls
│   │   ├── styles/       # CSS and styling
│   │   └── utils/        # Utility functions
│   └── public/           # Static assets
├── package.json          # Backend dependencies
├── client/package.json   # Frontend dependencies
└── README.md            # Project documentation
```

## 🔧 Key Features

### Backend Features
- **AI Integration**: OpenAI GPT-4 for flashcard generation
- **Authentication**: JWT-based user authentication
- **Database**: MongoDB with Mongoose ODM
- **API**: RESTful API with Express.js
- **Validation**: Joi schema validation
- **Security**: Helmet, CORS, rate limiting
- **SDG Tracking**: Impact measurement for SDGs 2, 3, 4

### Frontend Features
- **Modern UI**: React with TypeScript and Tailwind CSS
- **Responsive Design**: Mobile-first approach
- **Animations**: Framer Motion for smooth interactions
- **State Management**: React Query and Zustand
- **Internationalization**: Multi-language support
- **Accessibility**: WCAG compliant components

## 📊 SDG Impact Features

### SDG 2: Zero Hunger
- Agricultural best practices flashcards
- Food preservation techniques
- Sustainable farming methods
- Crop disease identification
- Market access strategies

### SDG 3: Good Health & Well-being
- Nutrition education flashcards
- Disease prevention guidelines
- Maternal and child health
- Mental health awareness
- First aid training

### SDG 4: Quality Education
- Adaptive learning algorithms
- Multi-language support
- Accessibility features
- Progress tracking
- Community learning

## 🎯 Usage Examples

### Generate Flashcards from Text

```javascript
// Example API call
const response = await fetch('/api/ai/generate-from-text', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    text: "Sustainable agriculture practices include crop rotation, organic farming, and water conservation techniques.",
    category: "agriculture",
    difficulty: "intermediate",
    language: "en",
    count: 10,
    sdgTargets: [2],
    learningStyle: "visual"
  })
});
```

### Generate Flashcards from Topic

```javascript
const response = await fetch('/api/ai/generate-from-topic', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
    'Authorization': `Bearer ${token}`
  },
  body: JSON.stringify({
    topic: "Nutrition and Healthy Eating",
    category: "nutrition",
    difficulty: "beginner",
    language: "es",
    count: 15,
    sdgTargets: [3],
    learningStyle: "kinesthetic"
  })
});
```

## 🔒 Security Features

- JWT token authentication
- Password hashing with bcrypt
- Rate limiting to prevent abuse
- Input validation and sanitization
- CORS configuration
- Helmet security headers
- Environment variable protection

## 📈 Analytics & Impact Tracking

The platform tracks:
- User engagement metrics
- Learning progress
- SDG contribution impact
- Community participation
- Content quality scores

## 🚀 Deployment

### Development
```bash
npm run dev
```

### Production
```bash
# Build frontend
cd client
npm run build
cd ..

# Start production server
npm start
```

### Docker Deployment
```bash
# Build and run with Docker
docker-compose up --build
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh token
- `GET /api/auth/me` - Get current user

### AI Generation Endpoints
- `POST /api/ai/generate-from-text` - Generate from text
- `POST /api/ai/generate-from-topic` - Generate from topic
- `POST /api/ai/translate` - Translate flashcards
- `GET /api/ai/stats` - Get AI statistics

### Flashcard Management
- `GET /api/flashcards` - Get flashcards
- `POST /api/flashcards` - Create flashcard
- `PUT /api/flashcards/:id` - Update flashcard
- `DELETE /api/flashcards/:id` - Delete flashcard

## 🐛 Troubleshooting

### Common Issues

1. **MongoDB Connection Error**
   - Ensure MongoDB is running
   - Check connection string in `.env`
   - Verify database permissions

2. **OpenAI API Error**
   - Verify API key is correct
   - Check API quota and billing
   - Ensure proper API key format

3. **Port Already in Use**
   - Change PORT in `.env`
   - Kill existing processes on port 5000/3000

4. **Build Errors**
   - Clear node_modules and reinstall
   - Check Node.js version compatibility
   - Verify all dependencies are installed

### Debug Mode

Enable debug logging:
```bash
DEBUG=* npm run dev
```

## 📞 Support

For support and questions:
- Create an issue on GitHub
- Check the documentation
- Review the troubleshooting guide

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Empowering communities through AI-driven education for sustainable development.**
