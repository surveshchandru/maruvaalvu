# Maruvaalvu AI - Quick Start Guide

## 🚀 Getting Started in 3 Simple Steps

### Step 1: Install Python Dependencies (2 minutes)

**On Windows:**
1. Open Command Prompt or PowerShell
2. Navigate to the project folder:
   ```
   cd Downloads\"PSG_Maruvalavu Nursing website"
   ```
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

**On macOS/Linux:**
1. Open Terminal
2. Navigate to the project folder
3. Install dependencies:
   ```
   pip3 install -r requirements.txt
   ```

### Step 2: Run the Application

**Windows Users:**
- Double-click `run.bat` in the project folder
- OR open Command Prompt and run: `python app.py`

**macOS/Linux Users:**
1. Open Terminal in the project folder
2. Run: `chmod +x run.sh` (first time only)
3. Run: `./run.sh`

### Step 3: Open in Browser

Once you see "Running on http://0.0.0.0:5000" in the console:
1. Open your web browser
2. Go to: **http://localhost:5000**
3. Look for the 💬 chatbot icon at the bottom-right corner

---

## 💬 Using the Chatbot

### First Time Opening

1. **Click the chatbot icon** (💬) at bottom-right
2. **Read the greeting** from Maruvaalvu AI
3. **Select your situation:**
   - Alcohol addiction
   - Smoking addiction
   - Substance abuse
   - Multiple addictions
   - Seeking information

### Chatbot Conversation Flow

**Phase 1: Understanding Your Situation**
- Chatbot asks about addiction type
- Asks about duration and frequency
- Inquires about daily patterns

**Phase 2: Gathering Context**
- Questions about triggers
- Family/support system
- Previous recovery attempts
- Current challenges

**Phase 3: Providing Support**
- Personalized recovery tips
- Practical coping strategies
- PSG Hospital helpline: **+91-422-4367000**
- Encouragement to seek professional help

### Tips for Best Experience

✅ **Do:**
- Be honest and open in your responses
- Share as much detail as you're comfortable with
- Take notes of tips provided
- Contact PSG Hospital for professional support

❌ **Don't:**
- Expect immediate medical treatment (seek professional help)
- Rely solely on chatbot for diagnosis
- Share sensitive personal information you're uncomfortable with
- Delay seeking professional medical help

---

## 🛠️ Configuration (Optional)

### Customizing the Chatbot

**Change Hospital Information:**
1. Edit `app.py`
2. Find the `SYSTEM_PROMPT` variable
3. Update hospital name and helpline number

**Change Chatbot Appearance:**
1. Edit `css/chatbot.css`
2. Modify colors (currently purple gradient)
3. Example: Change `#667eea` to any hex color

**Adjust Chatbot Behavior:**
1. Edit `app.py`
2. Modify the `SYSTEM_PROMPT` variable
3. Change conversation tone and guidelines

---

## ⚠️ Important Notes

### API Key Security
- The API key is currently visible in code
- For production deployment:
  1. Create a `.env` file (use `.env.example` as template)
  2. Store API key in `.env` file
  3. Never commit `.env` to version control

### Network Requirements
- Internet connection required (for OpenRouter API)
- Firewall must allow outgoing connection to openrouter.ai

### Supported Languages
- **English**: Full support
- **Tamil**: Full support
- Automatic bilingual responses

---

## 📱 Mobile Support

The chatbot works on mobile devices:
- Automatically adapts to phone screen size
- Full-screen chat window on small devices
- Touch-friendly interface
- Works on all modern browsers

---

## 🔧 Troubleshooting

### "Server not responding"
- Check if Flask is running
- Make sure port 5000 is not blocked
- Try accessing: http://localhost:5000

### "Chatbot not appearing"
- Clear browser cache (Ctrl+Shift+Delete on Windows)
- Hard refresh page (Ctrl+Shift+R)
- Check if JavaScript is enabled

### "No response from chatbot"
- Check internet connection
- Verify API key is correct
- Check Flask console for error messages

### "File not found" errors
- Ensure all files are in correct locations
- CSS should be in `css/` folder
- JavaScript should be in `js/` folder
- Images should be in `images/` folder

---

## 📧 Getting Help

If you encounter issues:

1. **Check the console logs** (F12 in browser)
2. **Review error messages** in Flask server window
3. **Verify file locations** match the README structure
4. **Ensure Python is installed** (run `python --version`)
5. **Check internet connection** for API calls

---

## 🚀 Next Steps

### To Deploy Online:
1. Use a hosting service (Heroku, PythonAnywhere, etc.)
2. Move API key to environment variables
3. Configure domain and SSL
4. Set up database for chat history

### To Extend Functionality:
1. Add user registration/login
2. Store conversation history
3. Add admin dashboard
4. Integrate hospital appointment system
5. Add video consultation feature

---

## 📞 Hospital Contact

**PSG Hospitals Coimbatore**
- **Helpline**: +91-422-4367000
- **Addiction Services**: Specialized treatment programs
- **24/7 Support**: Always available for emergencies

---

## Version Information
- **Chatbot Version**: 1.0
- **Python Version**: 3.8+
- **Flask Version**: 2.3.3
- **Last Updated**: February 2026

For more detailed information, see `README.md`
