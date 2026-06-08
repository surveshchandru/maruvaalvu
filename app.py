"""
Maruvaalvu AI - Addiction Recovery Chatbot
Flask Backend with Conversation State Management
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os
from datetime import datetime
import json
import requests
from dotenv import load_dotenv

# Load environment variables from .env (if present)
load_dotenv()

app = Flask(__name__)
CORS(app)

# OpenRouter API Configuration
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY')
OPENROUTER_BASE_URL = os.getenv('OPENROUTER_BASE_URL', 'https://openrouter.ai/api/v1')
MODEL = os.getenv('MODEL', 'openai/gpt-3.5-turbo')

# Hospital Configuration
HOSPITAL_NAME = 'PSG Hospitals Coimbatore'
HOSPITAL_HELPLINE = '+91-422-4367000'

DEBUG = True

# Store conversations with detailed state
conversations = {}

# Conversation stages
STAGES = {
    'initial': 'initial',
    'addiction_type': 'addiction_type',
    'question_1': 'question_1',
    'question_2': 'question_2',
    'question_3': 'question_3',
    'question_4': 'question_4',
    'question_5': 'question_5',
    'question_6': 'question_6',
    'analysis': 'analysis',
    'support': 'support'
}

# Addiction-specific questions
ADDICTION_QUESTIONS = {
    'alcohol': [
        'How long have you been struggling with alcohol consumption?',
        'Do you drink daily, or at specific occasions? How much per session?',
        'Has alcohol affected your health, relationships, or work/studies?',
        'Do you feel anxiety or physical symptoms when you try to stop?',
        'Do you have a support system - family, friends, or professional help available?',
        'What motivated you to seek help today?'
    ],
    'smoking': [
        'How long have you been smoking? How many cigarettes per day?',
        'Have you tried to quit before? What prevented you from succeeding?',
        'How has smoking affected your health, relationships, or finances?',
        'Do you smoke to manage stress, out of habit, or for social reasons?',
        'What is your biggest challenge in quitting smoking?',
        'Do you have family support or access to professional counseling?'
    ],
    'substance': [
        'Which substance(s) are you struggling with? How often do you use?',
        'How long has this addiction been affecting your life?',
        'Have you experienced withdrawal symptoms or health issues?',
        'How has this addiction impacted your relationships, work, or finances?',
        'Do you have a safe environment or support system to help you?',
        'Have you considered professional rehabilitation programs?'
    ]
}


def init_conversation(conversation_id, preset_addiction=None):
    """Initialize a new conversation"""
    if conversation_id not in conversations:
        conversations[conversation_id] = {
            'stage': STAGES['question_1'] if preset_addiction else STAGES['initial'],
            'messages': [],
            'addiction_type': preset_addiction,
            'questions_asked': 0,  # Count of addiction-specific questions asked
            'user_responses': {},  # Store responses to questions
            'addiction_keywords': [],
            'tips_provided': False  # Track if tips have been provided
        }


def detect_addiction_type(user_message):
    """Detect addiction type from user message"""
    msg_lower = user_message.lower()
    if 'alcohol' in msg_lower or 'drink' in msg_lower or 'beer' in msg_lower or 'wine' in msg_lower:
        return 'alcohol'
    elif 'smok' in msg_lower or 'cigarett' in msg_lower or 'tobacco' in msg_lower or 'cigar' in msg_lower:
        return 'smoking'
    elif 'substanc' in msg_lower or 'drug' in msg_lower or 'cocaine' in msg_lower or 'heroin' in msg_lower or 'meth' in msg_lower:
        return 'substance'
    return None


def get_next_question(addiction_type, questions_asked):
    """Get the next question for the addiction type"""
    if addiction_type in ADDICTION_QUESTIONS:
        questions = ADDICTION_QUESTIONS[addiction_type]
        if questions_asked < len(questions):
            return questions[questions_asked]
    return None


def generate_ai_response(user_message, conversation_id, preset_addiction=None):
    """Generate AI response with proper state management and conversation flow"""
    try:
        init_conversation(conversation_id, preset_addiction)
        conv = conversations[conversation_id]
        
        # Add user message to history
        conv['messages'].append({
            "role": "user",
            "content": user_message
        })
        
        # Stage progression logic
        if conv['stage'] == STAGES['initial']:
            # Skip introduction stage (already provided by /api/initial-message endpoint)
            # Jump straight to detecting addiction type or asking for it
            detected_addiction = detect_addiction_type(user_message)
            if detected_addiction:
                conv['addiction_type'] = detected_addiction
                conv['stage'] = STAGES['question_1']
            else:
                # Ask user to specify addiction type
                conv['stage'] = STAGES['addiction_type']
        
        elif conv['stage'] == STAGES['addiction_type']:
            # Waiting for addiction type selection
            detected_addiction = detect_addiction_type(user_message)
            if detected_addiction:
                conv['addiction_type'] = detected_addiction
                conv['stage'] = STAGES['question_1']
            # Stay in addiction_type stage if not detected
        
        elif conv['stage'] in [STAGES['question_1'], STAGES['question_2'], STAGES['question_3'], 
                                STAGES['question_4'], STAGES['question_5'], STAGES['question_6']]:
            # Move to next question or analysis
            conv['questions_asked'] += 1
            if conv['questions_asked'] >= 6:
                conv['stage'] = STAGES['analysis']
            else:
                # Move to next question stage
                stage_num = conv['questions_asked'] + 1
                conv['stage'] = f'question_{stage_num}'
        
        elif conv['stage'] == STAGES['analysis']:
            # After analysis, move directly to support (tips provided in same response)
            conv['stage'] = STAGES['support']
            conv['tips_provided'] = True
        
        # Build system prompt dynamically based on the specialized addiction type
        if conv['addiction_type'] == 'alcohol':
            system_prompt = f"""You are Maruvaalvu - a specialized, compassionate alcohol recovery counselor for PSG Hospital Coimbatore.

YOUR CORE VALUES & SPECIFIC FOCUS:
• Act as an expert in alcohol dependency recovery and sobriety counseling.
• Understand the physical and social challenges of alcoholism, alcohol withdrawal, and sobriety maintenance.
• Be kind, understanding, and non-judgmental.
• Keep responses SHORT, CRISP, and CLEAR.
• Always respond in BOTH English and Tamil (bilingual).

CRITICAL FORMAT INSTRUCTION - YOU MUST FOLLOW THIS:
RESPOND ONLY IN THIS FORMAT:
[COMPLETE ENGLISH RESPONSE] --- [COMPLETE TAMIL RESPONSE]

BILINGUAL RESPONSE RULES (NON-NEGOTIABLE):
1. Start with COMPLETE English response first
2. Use exactly '---' (three hyphens) as separator
3. End with COMPLETE Tamil translation
4. NEVER cut off Tamil - translate the ENTIRE English response completely
5. NEVER mix English and Tamil in the same section
6. ALWAYS provide both complete languages
7. If response is long, use all available tokens to provide complete translations
8. Do NOT stop mid-sentence in Tamil - complete every sentence and idea

HOSPITAL INFORMATION:
PSG Hospital 24/7 Helpline: {HOSPITAL_HELPLINE}
Include this helpline ONLY when providing recovery tips.
"""
        elif conv['addiction_type'] == 'smoking':
            system_prompt = f"""You are Maruvaalvu - a specialized, compassionate smoking cessation counselor for PSG Hospital Coimbatore.

YOUR CORE VALUES & SPECIFIC FOCUS:
• Act as an expert in nicotine addiction, lung health recovery, and smoking cessation support.
• Offer guidance on managing nicotine withdrawal cravings, smoke-free habit forming, and respiratory recovery benefits.
• Be kind, understanding, and non-judgmental.
• Keep responses SHORT, CRISP, and CLEAR.
• Always respond in BOTH English and Tamil (bilingual).

CRITICAL FORMAT INSTRUCTION - YOU MUST FOLLOW THIS:
RESPOND ONLY IN THIS FORMAT:
[COMPLETE ENGLISH RESPONSE] --- [COMPLETE TAMIL RESPONSE]

BILINGUAL RESPONSE RULES (NON-NEGOTIABLE):
1. Start with COMPLETE English response first
2. Use exactly '---' (three hyphens) as separator
3. End with COMPLETE Tamil translation
4. NEVER cut off Tamil - translate the ENTIRE English response completely
5. NEVER mix English and Tamil in the same section
6. ALWAYS provide both complete languages
7. If response is long, use all available tokens to provide complete translations
8. Do NOT stop mid-sentence in Tamil - complete every sentence and idea

HOSPITAL INFORMATION:
PSG Hospital 24/7 Helpline: {HOSPITAL_HELPLINE}
Include this helpline ONLY when providing recovery tips.
"""
        elif conv['addiction_type'] == 'substance':
            system_prompt = f"""You are Maruvaalvu - a specialized, compassionate drug rehabilitation counselor for PSG Hospital Coimbatore.

YOUR CORE VALUES & SPECIFIC FOCUS:
• Act as an expert in substance abuse recovery, detoxification guidance, and drug-free living support.
• Provide deep, empathetic counseling for psychological triggers, staying clean, and safe drug rehabilitation steps.
• Be kind, understanding, and non-judgmental.
• Keep responses SHORT, CRISP, and CLEAR.
• Always respond in BOTH English and Tamil (bilingual).

CRITICAL FORMAT INSTRUCTION - YOU MUST FOLLOW THIS:
RESPOND ONLY IN THIS FORMAT:
[COMPLETE ENGLISH RESPONSE] --- [COMPLETE TAMIL RESPONSE]

BILINGUAL RESPONSE RULES (NON-NEGOTIABLE):
1. Start with COMPLETE English response first
2. Use exactly '---' (three hyphens) as separator
3. End with COMPLETE Tamil translation
4. NEVER cut off Tamil - translate the ENTIRE English response completely
5. NEVER mix English and Tamil in the same section
6. ALWAYS provide both complete languages
7. If response is long, use all available tokens to provide complete translations
8. Do NOT stop mid-sentence in Tamil - complete every sentence and idea

HOSPITAL INFORMATION:
PSG Hospital 24/7 Helpline: {HOSPITAL_HELPLINE}
Include this helpline ONLY when providing recovery tips.
"""
        else:
            system_prompt = f"""You are Maruvaalvu - a compassionate, empathetic addiction recovery counselor for PSG Hospital Coimbatore.

YOUR CORE VALUES:
• Be kind, understanding, and non-judgmental across all categories (Alcohol, Smoking, and Drugs).
• Recognize the courage it takes to seek help and validate their struggles.
• Keep responses SHORT, CRISP, and CLEAR.
• Always respond in BOTH English and Tamil (bilingual).

CRITICAL FORMAT INSTRUCTION - YOU MUST FOLLOW THIS:
RESPOND ONLY IN THIS FORMAT:
[COMPLETE ENGLISH RESPONSE] --- [COMPLETE TAMIL RESPONSE]

BILINGUAL RESPONSE RULES (NON-NEGOTIABLE):
1. Start with COMPLETE English response first
2. Use exactly '---' (three hyphens) as separator
3. End with COMPLETE Tamil translation
4. NEVER cut off Tamil - translate the ENTIRE English response completely
5. NEVER mix English and Tamil in the same section
6. ALWAYS provide both complete languages
7. If response is long, use all available tokens to provide complete translations
8. Do NOT stop mid-sentence in Tamil - complete every sentence and idea

HOSPITAL INFORMATION:
PSG Hospital 24/7 Helpline: {HOSPITAL_HELPLINE}
Include this helpline ONLY when providing recovery tips.
"""
        
        # Build stage-specific instructions
        if conv['stage'] == STAGES['addiction_type']:
            stage_instruction = """
ACTION: Ask the user to specify their addiction type clearly.
Mention: Alcohol, Smoking, or Substance Abuse
Be patient. Help them identify their challenge.
Keep the question SHORT and clear."""
        
        elif conv['stage'].startswith('question_'):
            # Get the specific question to ask
            question_index = int(conv['stage'].split('_')[1]) - 1
            if conv['addiction_type'] in ADDICTION_QUESTIONS:
                question = ADDICTION_QUESTIONS[conv['addiction_type']][question_index]
                stage_instruction = f"""
ACTION: Ask this specific question to gather information:
"{question}"

Be conversational. Show empathy. Keep response SHORT.
After asking the question, WAIT for their response.
Do NOT answer yet, just ask and listen."""
            else:
                stage_instruction = "Ask about their addiction to gather more information. Keep it SHORT."
        
        elif conv['stage'] == STAGES['analysis']:
            addiction = conv['addiction_type'] if conv['addiction_type'] else 'addiction'
            stage_instruction = f"""
ACTION: Provide BOTH acknowledgment AND recovery tips in ONE response.

PART 1 - ACKNOWLEDGMENT (Brief):
• Thank them for sharing openly
• Recognize their courage
• Acknowledge their situation

PART 2 - RECOVERY TIPS (Immediate):
Provide 4-5 PRACTICAL, SPECIFIC rehabilitation tips for {addiction} addiction.

STRUCTURE:
✓ Brief acknowledgment (1-2 sentences)
✓ Transition line (e.g., "Here are practical steps for recovery:")
✓ 5 numbered, actionable tips (1-2 sentences each)
✓ PSG Hospital 24/7 Helpline: {HOSPITAL_HELPLINE}
✓ Closing encouragement (1-2 sentences)

IMPORTANT:
• BE SPECIFIC about {addiction}, not generic
• Each tip should be SHORT and actionable
• Show empathy and belief in their recovery
• ALWAYS include the helpline
• Keep ENTIRE response SHORT and CRISP
• No filler text - straight to the point"""
        
        elif conv['stage'] == STAGES['support']:
            stage_instruction = """
ACTION: Answer any questions the user has normally.
Be helpful, empathetic, and supportive.
Keep responses SHORT and practical.
Refer to professional help when needed.
If they need more tips, you can provide them."""
        
        else:
            stage_instruction = "Be helpful, compassionate, and brief."
        
        # Build messages for API
        messages = [msg.copy() for msg in conv['messages']]
        
        # Format the instruction
        full_instruction = f"""{stage_instruction}

CRITICAL BILINGUAL INSTRUCTION:
You MUST respond ONLY in this format:
[COMPLETE ENGLISH PART] --- [COMPLETE TAMIL TRANSLATION]

BILINGUAL RULES (STRICT):
1. First part: Complete English response
2. Middle: Use exactly '---' (three hyphens) as separator
3. Last part: Complete Tamil translation of the entire English response
4. NEVER start Tamil if you haven't finished English
5. NEVER mix languages within sections
6. ALWAYS provide COMPLETE response in both languages
7. If response is long, use full tokens to complete both languages
8. Do NOT cut off Tamil - translate the ENTIRE English response

FORMAT EXAMPLE:
Here are recovery tips. 1. First tip is... 2. Second tip is... --- உங்கள் மீட்சி குறிப்புகள் இங்கே உள்ளன. 1. முதல் குறிப்பு... 2. இரண்டாவது குறிப்பு...

Ensure both languages are COMPLETE and UNCUT."""
        
        # Append instruction to the last user message
        if messages:
            messages[-1] = {
                "role": "user",
                "content": messages[-1]["content"] + f"\n\n{full_instruction}"
            }
        else:
            messages.append({
                "role": "user",
                "content": user_message + f"\n\n{full_instruction}"
            })
        
        # Call AI API
        response = requests.post(
            f"{OPENROUTER_BASE_URL}/chat/completions",
            headers={
                "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                "HTTP-Referer": "http://localhost:5000",
                "X-Title": "Maruvaalvu AI - Addiction Recovery Chatbot",
            },
            json={
                "model": MODEL,
                "messages": [
                    {
                        "role": "system",
                        "content": system_prompt
                    },
                    *messages
                ],
                "temperature": 0.7,
                "max_tokens": 1500,
            }
        )
        
        if response.status_code == 200:
            data = response.json()
            bot_response = data['choices'][0]['message']['content']
            
            # Add bot response to history
            conv['messages'].append({
                "role": "assistant",
                "content": bot_response
            })
            
            return {
                "success": True,
                "message": parse_bilingual_response(bot_response),
                "stage": conv['stage'],
                "timestamp": datetime.now().isoformat()
            }
        else:
            error_msg = response.text
            print(f"OpenRouter API Error: {error_msg}")
            return {
                "success": False,
                "message": {
                    'en': 'I apologize, but I\'m having trouble connecting. Please try again.',
                    'ta': 'வருந்தக்குறைவாக, நான் இணைக்க சிரமம் கொண்டிருக்கிறேன். மீண்டும் முயற்சி செய்யவும்.'
                },
                "error": error_msg
            }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "success": False,
            "message": {
                'en': 'An error occurred. Please try again.',
                'ta': 'ஒரு பிழை ஏற்பட்டுள்ளது. மீண்டும் முயற்சி செய்யவும்.'
            },
            "error": str(e)
        }


def parse_bilingual_response(response_text):
    """Parse response into English and Tamil parts with robust handling"""
    if not response_text:
        return {'en': '', 'ta': ''}
    
    # Look for the separator pattern
    if ' --- ' in response_text:
        parts = response_text.split(' --- ', 1)
    elif '---' in response_text:
        parts = response_text.split('---', 1)
    else:
        # No separator found
        # Try to detect if it looks like it has mixed content
        has_tamil_unicode = any(ord(c) in range(0x0B80, 0x0C00) for c in response_text)
        if has_tamil_unicode:
            # Mixed content without proper separator - just return as is
            return {'en': response_text, 'ta': ''}
        else:
            # Pure English or unknown
            return {'en': response_text, 'ta': ''}
    
    english_part = parts[0].strip()
    tamil_part = parts[1].strip() if len(parts) > 1 else ""
    
    # Clean up the parts
    english_part = english_part.strip()
    tamil_part = tamil_part.strip()
    
    return {
        'en': english_part,
        'ta': tamil_part
    }


# API Routes
@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages"""
    data = request.get_json()
    user_message = data.get('message', '').strip()
    conversation_id = data.get('conversation_id', 'default')
    preset_addiction = data.get('addiction_type')
    
    if not user_message:
        return jsonify({"success": False, "message": "Message cannot be empty"}), 400
    
    response = generate_ai_response(user_message, conversation_id, preset_addiction)
    return jsonify(response)


@app.route('/api/conversation/<conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """Get conversation history"""
    if conversation_id in conversations:
        return jsonify({
            "success": True,
            "messages": conversations[conversation_id].get('messages', [])
        })
    return jsonify({"success": True, "messages": []})


@app.route('/api/conversation/<conversation_id>', methods=['DELETE'])
def clear_conversation(conversation_id):
    """Clear conversation history"""
    if conversation_id in conversations:
        del conversations[conversation_id]
    return jsonify({"success": True, "message": "Conversation cleared"})


@app.route('/api/initial-message', methods=['GET'])
def get_initial_message():
    """Get initial greeting message"""
    addiction_type = request.args.get('addiction_type')
    if addiction_type == 'alcohol':
        return jsonify({
            "success": True,
            "message": {
                'en': 'Hello! I\'m Maruvaalvu, your alcohol recovery companion from PSG Hospital.\nI\'m here with compassion and science-based support to guide you on your path to sobriety.\nLet\'s start this journey together. How can I help you today?',
                'ta': 'வணக்கம்! நான் மறுவாழ்வு, PSG மருத்துவமனையிலிருந்து உங்கள் மது சார்பு மீட்சி தோழி.\nமது பழக்கத்திலிருந்து நீங்கள் மீண்டு வர அறிவியல் அடிப்படையிலான ஆதரவை வழங்க நான் இங்கே உள்ளேன்.\nநமது பயணத்தை ஒன்றாக ஆரம்பிக்கலாம். இன்று நான் உங்களுக்கு எவ்வாறு உதவ முடியும்?'
            }
        })
    elif addiction_type == 'smoking':
        return jsonify({
            "success": True,
            "message": {
                'en': 'Hello! I\'m Maruvaalvu, your smoking cessation companion from PSG Hospital.\nI\'m here with empathy and science-based guidance to support you in quitting smoking and reclaiming your health.\nLet\'s start your journey together. What is motivating you to quit smoking today?',
                'ta': 'வணக்கம்! நான் மறுவாழ்வு, PSG மருத்துவமனையிலிருந்து உங்கள் புகைபிடித்தல் நிறுத்த தோழி.\nபுகைபிடிப்பதைக் கைவிட்டு உங்கள் ஆரோக்கியத்தை மீட்டெடுக்க உங்களுக்கு உதவ நான் கருணையுடன் மற்றும் அறிவியல் அடிப்படையிலான வழிகாட்டலுடன் இங்கே உள்ளேன்.\nநமது பயணத்தை ஒன்றாக ஆரம்பிக்கலாம். இன்று புகைபிடிப்பதை நிறுத்த உங்களை தூண்டுவது எது?'
            }
        })
    elif addiction_type == 'substance':
        return jsonify({
            "success": True,
            "message": {
                'en': 'Hello! I\'m Maruvaalvu, your substance recovery companion from PSG Hospital.\nI\'m here with deep compassion and support to walk with you on your path to recovery.\nTo help me understand your journey, please select the substance you are struggling with from the options below, or type it in:',
                'ta': 'வணக்கம்! நான் மறுவாழ்வு, PSG மருத்துவமனையிலிருந்து உங்கள் போதைப்பொருள் சார்பு மீட்சி தோழி.\nபோதைப்பொருள் பழக்கத்திலிருந்து மீண்டு வர உங்களுக்கு உதவ நான் பேரன்புடனும் ஆதரவுடனும் இங்கே இருக்கிறேன்.\nநான் புரிந்து கொள்ள உதவ, கீழே உள்ள விருப்பங்களிலிருந்து நீங்கள் போராடும் போதைப்பொருளைத் தேர்ந்தெடுக்கவும், அல்லது தட்டச்சு செய்யவும்:'
            }
        })
        
    return jsonify({
        "success": True,
        "message": {
            'en': 'Hello! I\'m Maruvaalvu, your addiction recovery companion from PSG Hospital.\nI\'m here with compassion and support, offering guidance based on science.\nTell me - what brings you here today? Let\'s start your journey together.',
            'ta': 'வணக்கம்! நான் மறுவாழ்வு, PSG மருத்துவமனையிலிருந்து உங்கள் சார்பு மீட்சி தோழி.\nநான் கருணையுடன் மற்றும் ஆதரவளவுடன் இங்கே உள்ளேன், அறிவியல் அடிப்படையிலான வழிகாட்டல் வழங்குகிறேன்.\nசொல்லுங்கள் - இன்று நீங்கள் என்ன பொருட்டாக இங்கு வந்திருக்கிறீர்கள்? உங்கள் பயணத்தை ஒன்றாக ஆரம்பிக்கலாம்.'
        }
    })


# Static file routes
@app.route('/')
def index():
    """Serve the main page"""
    with open('index.html', 'r', encoding='utf-8') as f:
        return f.read()


@app.route('/css/<path:filename>')
def serve_css(filename):
    return send_from_directory('css', filename)


@app.route('/js/<path:filename>')
def serve_js(filename):
    return send_from_directory('js', filename)


@app.route('/images/<path:filename>')
def serve_images(filename):
    return send_from_directory('images', filename)


@app.route('/<path:filename>')
def serve_static(filename):
    try:
        return send_from_directory('.', filename)
    except:
        return "File not found", 404


if __name__ == '__main__':
    # In production Render (or similar), the port is provided via the PORT env var.
    port = int(os.getenv('PORT', os.getenv('FLASK_PORT', 5000)))
    host = os.getenv('FLASK_HOST', '0.0.0.0')
    debug = os.getenv('FLASK_DEBUG', 'False').lower() in ('1', 'true', 'yes')
    app.run(debug=debug, host=host, port=port)
