# 🚀 Quick Start Guide - AI Flashcard Generator

Get your AI-powered flashcard generator running in minutes!

## ⚡ Super Quick Start (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Environment File
Create a `.env` file in the root directory:
```env
SECRET_KEY=your-secret-key-here
DATABASE_URL=mysql://root:password@localhost/flashcard_generator
HUGGING_FACE_API_KEY=your-api-key-here
```

### 3. Set Up Database (Optional)
If you don't have MySQL set up, the app will work with the fallback generation:
```bash
# Create MySQL database (if you have MySQL)
mysql -u root -p
CREATE DATABASE flashcard_generator;
exit;
```

### 4. Run the Application
```bash
python app.py
```

### 5. Open in Browser
Visit: **http://localhost:5000**

## 🎯 What You Can Do Right Now

### Generate Flashcards
1. **Paste Study Notes** in the textarea
2. **Click "Generate Flashcards"**
3. **Study** with interactive cards!

### Example Study Notes to Try
```
Photosynthesis is the process by which plants convert sunlight into energy. 
The main components are chlorophyll, carbon dioxide, and water. 
This process produces oxygen as a byproduct. 
Plants use this energy to grow and survive.
```

### Interactive Features
- **🔄 Flip Cards**: Click card or press Spacebar
- **⬅️➡️ Navigate**: Arrow keys or buttons
- **🔀 Shuffle**: Ctrl+S or shuffle button
- **⌨️ Keyboard Shortcuts**: Full keyboard support

## 🛠️ Troubleshooting

### App Won't Start?
```bash
# Check if port 5000 is in use
netstat -an | grep 5000

# Use different port
python app.py --port 5001
```

### Database Connection Issues?
- The app works without MySQL (uses fallback generation)
- Check your `.env` file database URL
- Make sure MySQL is running

### No AI Generation?
- Hugging Face API key is optional
- App uses simple fallback generation if no API key
- Get free API key at: https://huggingface.co/settings/tokens

## 📱 Features Available

✅ **AI-Powered Generation** - Transform notes into flashcards  
✅ **Interactive UI** - Beautiful 3D flip animations  
✅ **Keyboard Navigation** - Full keyboard support  
✅ **Persistent Storage** - Save and retrieve flashcard sets  
✅ **Responsive Design** - Works on all devices  
✅ **Modern Animations** - Smooth transitions and effects  

## 🎓 Ready to Study?

Your AI Flashcard Generator is now ready! 

**Start studying smarter today! 🚀**

---

*Need help? Check the full documentation in `README_FLASK.md`*
