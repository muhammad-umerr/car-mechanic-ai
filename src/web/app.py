"""
Flask web application for AI Car Fault Diagnosis Chatbot
Modern web-based interface with chat functionality
"""
import os
import json
import sys
from datetime import datetime
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from src.core.predict import FaultDiagnosticSystem
from src.core.utils import find_similar_symptom
from src.core.dataset import SYMPTOMS, get_fault_names
import secrets

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TEMPLATES_DIR = os.path.join(BASE_DIR, 'templates')
STATIC_DIR = os.path.join(BASE_DIR, 'static')
MODEL_PATH = os.path.join(BASE_DIR, 'models', 'random_forest_model.pkl')

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

app = Flask(__name__, template_folder=TEMPLATES_DIR, static_folder=STATIC_DIR)
app.secret_key = secrets.token_hex(16)
CORS(app)

# Initialize the diagnostic system
diagnostic_system = None
symptoms_info = None

def init_diagnostic_system():
    """Initialize the diagnostic system on app startup"""
    global diagnostic_system, symptoms_info
    try:
        diagnostic_system = FaultDiagnosticSystem(MODEL_PATH)
        symptoms_info = SYMPTOMS
        print("[OK] Diagnostic system initialized")
        print(f"[OK] Loaded {len(symptoms_info)} symptoms")
    except Exception as e:
        print(f"[ERROR] Error initializing diagnostic system: {e}")

# Initialize on startup
init_diagnostic_system()

# Chat history storage (in-memory for demo, can use database for production)
chat_sessions = {}

@app.route('/')
def index():
    """Serve the main chatbot interface"""
    return render_template('index.html')

@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat messages and symptom input"""
    data = request.json
    user_message = data.get('message', '').strip()
    session_id = data.get('session_id', 'default')
    message_type = data.get('type', 'text')  # 'text', 'symptom_select', 'custom_symptom'
    
    if not user_message:
        return jsonify({'error': 'Empty message'}), 400
    
    # Initialize session if needed
    if session_id not in chat_sessions:
        chat_sessions[session_id] = {
            'messages': [],
            'selected_symptoms': {},
            'custom_symptoms': [],
            'created_at': datetime.now().isoformat()
        }
    
    session_data = chat_sessions[session_id]
    
    try:
        # Process different message types
        if message_type == 'symptom_select':
            # User selected symptoms from list
            response = handle_symptom_selection(user_message, session_data)
        elif message_type == 'custom_symptom':
            # User entered custom symptom
            response = handle_custom_symptom(user_message, session_data)
        elif message_type == 'diagnose':
            # Request diagnosis
            response = handle_diagnosis(session_data)
        else:
            # Regular text input
            response = handle_text_input(user_message, session_data)
        
        # Add to chat history
        session_data['messages'].append({
            'type': 'user',
            'content': user_message,
            'timestamp': datetime.now().isoformat()
        })
        session_data['messages'].append({
            'type': 'assistant',
            'content': response,
            'timestamp': datetime.now().isoformat()
        })
        
        return jsonify({
            'success': True,
            'response': response,
            'session_id': session_id
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/symptoms', methods=['GET'])
def get_symptoms():
    """Get list of all available symptoms"""
    if not symptoms_info:
        return jsonify({'error': 'System not initialized'}), 500
    
    return jsonify({'symptoms': symptoms_info})

@app.route('/api/diagnose', methods=['POST'])
def diagnose():
    """Run diagnosis with selected symptoms"""
    try:
        data = request.json
        symptoms_list = data.get('symptoms', [])
        
        if not symptoms_list:
            return jsonify({'error': 'No symptoms provided'}), 400
        
        if not diagnostic_system:
            return jsonify({'error': 'System not initialized'}), 500
        
        # Create symptoms dictionary with all symptoms
        symptoms_dict = {key: 0 for key in symptoms_info.keys()}
        selected_symptom_names = []
        
        for symptom in symptoms_list:
            if symptom in symptoms_dict:
                symptoms_dict[symptom] = 1
                selected_symptom_names.append(symptoms_info.get(symptom, symptom))
        
        # Run diagnosis
        diagnosis = diagnostic_system.diagnose(symptoms_dict)
        
        # Get solutions/causes
        fault_class = diagnosis.get('predicted_fault_class', 0)
        solutions = diagnostic_system.get_possible_causes(fault_class)
        
        # Format response
        response = {
            'success': True,
            'selected_symptoms': selected_symptom_names,
            'diagnosis': {
                'predicted_fault': diagnosis['predicted_fault'],
                'confidence': float(diagnosis['confidence']) if diagnosis.get('confidence') else 0.5,
                'solutions': solutions,
                'ranked_faults': [
                    {
                        'fault': fault['fault'],
                        'probability': float(fault['probability'])
                    }
                    for fault in diagnosis.get('ranked_faults', [])[:5]
                ]
            }
        }
        
        return jsonify(response)
    
    except Exception as e:
        print(f"[ERROR] Error in /api/diagnose: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Diagnosis error: {str(e)}'}), 500

@app.route('/api/suggest-symptoms', methods=['POST'])
def suggest_symptoms():
    """Get symptom suggestions based on user input"""
    data = request.json
    query = data.get('query', '').strip().lower()
    
    if not query or len(query) < 2:
        return jsonify({'suggestions': []})
    
    if not symptoms_info:
        return jsonify({'error': 'System not initialized'}), 500
    
    # Find matching symptoms
    suggestions = []
    for key, name in symptoms_info.items():
        if query in name.lower():
            suggestions.append({'key': key, 'name': name})
    
    # Limit to top 5 suggestions
    return jsonify({'suggestions': suggestions[:5]})

@app.route('/api/match-custom', methods=['POST'])
def match_custom_symptom():
    """Match user's custom symptom to predefined symptoms"""
    data = request.json
    custom_symptom = data.get('symptom', '').strip()
    
    if not custom_symptom:
        return jsonify({'error': 'Empty symptom'}), 400
    
    if not symptoms_info:
        return jsonify({'error': 'System not initialized'}), 500
    
    # Find best match
    best_match, confidence = find_similar_symptom(
        custom_symptom, 
        symptoms_info, 
        threshold=0.3
    )
    
    if best_match:
        matches = []
        # Get top 5 matches
        from difflib import SequenceMatcher
        all_matches = []
        for sym_key, sym_desc in symptoms_info.items():
            score = SequenceMatcher(None, custom_symptom.lower(), sym_desc.lower()).ratio()
            all_matches.append({'key': sym_key, 'name': sym_desc, 'score': score})
        
        all_matches.sort(key=lambda x: x['score'], reverse=True)
        matches = all_matches[:5]
        
        return jsonify({
            'best_match': {
                'key': best_match,
                'name': symptoms_info[best_match],
                'confidence': confidence
            },
            'alternatives': matches
        })
    else:
        return jsonify({'error': 'No matches found'}), 404

@app.route('/api/chat-history', methods=['GET'])
def get_chat_history():
    """Get chat history for a session"""
    session_id = request.args.get('session_id', 'default')
    
    if session_id not in chat_sessions:
        return jsonify({'messages': []})
    
    return jsonify({'messages': chat_sessions[session_id]['messages']})

@app.route('/api/export', methods=['POST'])
def export_chat():
    """Export chat and diagnosis results"""
    data = request.json
    session_id = data.get('session_id', 'default')
    format_type = data.get('format', 'txt')  # 'txt' or 'json'
    
    if session_id not in chat_sessions:
        return jsonify({'error': 'Session not found'}), 404
    
    session_data = chat_sessions[session_id]
    
    if format_type == 'json':
        content = json.dumps(session_data, indent=2)
        filename = f"diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        mimetype = 'application/json'
    else:  # txt
        content = format_chat_for_export(session_data)
        filename = f"diagnosis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        mimetype = 'text/plain'
    
    return jsonify({
        'content': content,
        'filename': filename,
        'mimetype': mimetype
    })

@app.route('/api/clear-session', methods=['POST'])
def clear_session():
    """Clear chat session"""
    data = request.json
    session_id = data.get('session_id', 'default')
    
    if session_id in chat_sessions:
        del chat_sessions[session_id]
    
    return jsonify({'success': True})

# Helper functions

def detect_symptoms_in_text(text):
    """Detect symptoms mentioned in user text"""
    detected = []
    lower_text = text.lower()
    
    for key, name in symptoms_info.items():
        if name.lower() in lower_text or key.lower().replace('_', ' ') in lower_text:
            detected.append(key)
    
    return detected

def handle_text_input(message, session_data):
    """Handle regular text input"""
    lower_msg = message.lower()
    
    # Check for greeting or help
    if any(word in lower_msg for word in ['hello', 'hi', 'start', 'begin', 'help', 'hey', 'what', 'how']):
        return """Hey there! 👋 I'm your AI Car Fault Diagnosis Assistant.

I'm here to help figure out what's going on with your vehicle. Here's how we can work together:

**You can:**
• Describe your symptoms naturally — just tell me what's happening (e.g., "my engine is making noise")
• Select symptoms from our list — click the "View All Symptoms" button to browse
• Chat casually — I'll try to understand and help guide you

**What I can diagnose:**
I can identify issues like spark plug problems, brake issues, transmission concerns, fuel injector clogs, alternator failures, and suspension problems.

So, what's going on with your car? What symptoms are you experiencing?"""
    
    if any(word in lower_msg for word in ['list', 'symbols', 'show', 'see', 'all', 'available', 'options']):
        return """Great! I have 50+ different symptoms in my database that I can check for. Here are some examples:

**Engine Issues:** noise, knocking, rough idle, overheating, poor acceleration, smoke
**Brake Problems:** grinding, soft pedal, hard pedal, pulling, noise
**Transmission:** slipping, noise, difficulty shifting, fluid leak
**Fuel System:** poor efficiency, hesitation, injector issues
**Electrical:** battery problems, alternator issues, warning lights
**Cooling:** overheating, coolant leak, fan issues
**Suspension:** bouncing, pulling, clunking sounds

Click the "📋 View All Symptoms" button to see the complete list and select the ones your car is experiencing!"""
    
    # Detect symptoms in natural language
    detected = detect_symptoms_in_text(message)
    if detected:
        for symptom_key in detected:
            session_data['selected_symptoms'][symptom_key] = 1

        names = [symptoms_info.get(s, s) for s in detected[:5]]
        extra = f" (and {len(detected)-5} more)" if len(detected) > 5 else ""
        return f"""I caught a few things from what you said! 🎯

**I detected:** {', '.join(names)}{extra}

Would you like me to:
1. **Analyze these symptoms** and give you a diagnosis
2. **Add more symptoms** to get a more accurate result
3. **Browse the full symptom list** if you're experiencing other issues too"""
    
    # Default response
    return """I'm not quite sure what you mean, but I'm ready to help! 😊

Here are some ways you can describe your car problems:
• "My engine is making a knocking sound"
• "The brakes feel soft when I press them"
• "Poor fuel efficiency lately"
• "Warning lights on the dashboard"

Or just click **"View All Symptoms"** to browse through everything I can diagnose.

What's happening with your car?"""

def handle_symptom_selection(symptoms_str, session_data):
    """Handle symptom selection from list"""
    try:
        # Parse comma-separated symptom numbers
        if '-' in symptoms_str:  # Handle ranges like "1-5"
            parts = symptoms_str.split('-')
            start = int(parts[0].strip())
            end = int(parts[1].strip())
            indices = range(start, end + 1)
        else:
            indices = [int(x.strip()) for x in symptoms_str.split(',')]
        
        symptom_list = list(symptoms_info.items())
        selected = {}
        
        for idx in indices:
            if 1 <= idx <= len(symptom_list):
                key, name = symptom_list[idx - 1]
                selected[key] = 1
                session_data['selected_symptoms'][key] = 1
        
        if selected:
            selected_names = [symptoms_info[key] for key in selected.keys()]
            return f"""✓ Selected {len(selected)} symptoms:
{chr(10).join(f"• {name}" for name in selected_names)}

Would you like to:
- Add more symptoms?
- Add custom symptoms?
- Get diagnosis?"""
        else:
            return "No valid symptoms selected. Please try again with numbers 1-50."
    
    except ValueError:
        return "Please provide symptom numbers separated by commas (e.g., 1,5,10) or a range (e.g., 1-5)."

def handle_custom_symptom(symptom_text, session_data):
    """Handle custom symptom input"""
    best_match, confidence = find_similar_symptom(
        symptom_text, 
        symptoms_info, 
        threshold=0.3
    )
    
    if best_match and confidence > 0.5:
        session_data['custom_symptoms'].append({
            'user_input': symptom_text,
            'matched_to': best_match,
            'confidence': confidence
        })
        session_data['selected_symptoms'][best_match] = 1
        
        return f"""✓ Matched custom symptom:
**Your input:** "{symptom_text}"
**Matched to:** {symptoms_info[best_match]}
**Confidence:** {confidence*100:.1f}%

Would you like to add more symptoms or get a diagnosis?"""
    else:
        # Show top matches
        from difflib import SequenceMatcher
        all_matches = []
        for sym_key, sym_desc in symptoms_info.items():
            score = SequenceMatcher(None, symptom_text.lower(), sym_desc.lower()).ratio()
            all_matches.append((sym_key, sym_desc, score))
        
        all_matches.sort(key=lambda x: x[2], reverse=True)
        
        matches_text = "\n".join([
            f"{i+1}. {desc} ({score*100:.1f}%)"
            for i, (key, desc, score) in enumerate(all_matches[:5])
        ])
        
        return f"""Closest matches for "{symptom_text}":

{matches_text}

Please choose one or describe your symptom differently."""

def handle_diagnosis(session_data):
    """Generate diagnosis based on selected symptoms"""
    if not session_data['selected_symptoms']:
        return "No symptoms selected yet. Please select or add symptoms first!"
    
    try:
        # Prepare symptoms dict with all symptoms (0 or 1)
        all_symptoms = {key: 0 for key in symptoms_info.keys()}
        all_symptoms.update(session_data['selected_symptoms'])
        
        # Get diagnosis
        diagnosis = diagnostic_system.diagnose(all_symptoms)
        
        # Format response
        symptoms_list = [
            symptoms_info[key] 
            for key, value in session_data['selected_symptoms'].items() 
            if value == 1
        ]
        
        custom_info = ""
        if session_data['custom_symptoms']:
            custom_info = "\n**Custom symptoms matched:**\n"
            for custom in session_data['custom_symptoms']:
                custom_info += f"• \"{custom['user_input']}\" → {symptoms_info[custom['matched_to']]} ({custom['confidence']*100:.1f}%)\n"
        
        diagnosis_text = f"""🔝 **VEHICLE FAULT DIAGNOSIS REPORT**

**Detected Symptoms:**
{chr(10).join(f"• {name}" for name in symptoms_list)}
{custom_info}

🎯 **PRIMARY DIAGNOSIS:**
**Fault:** {diagnosis['predicted_fault']}
**Confidence:** {diagnosis['confidence']*100:.1f}%

📋 **Recommended Actions:**
{diagnostic_system.get_possible_causes(diagnosis['predicted_fault_class'])}

⚠︝ **Other Possible Faults:**"""
        
        for i, fault in enumerate(diagnosis['ranked_faults'][1:4], 1):
            diagnosis_text += f"\n{i}. {fault['fault']} ({fault['probability']*100:.1f}%)"
        
        diagnosis_text += "\n\n💡 **Recommendation:** Please consult a professional mechanic for confirmation and repairs."
        
        return diagnosis_text
    
    except Exception as e:
        return f"Error generating diagnosis: {str(e)}"

def format_chat_for_export(session_data):
    """Format chat session for text export"""
    output = "="*60 + "\n"
    output += "CAR FAULT DIAGNOSIS - CHAT EXPORT\n"
    output += "="*60 + "\n\n"
    output += f"Session Date: {session_data['created_at']}\n\n"
    
    output += "CHAT HISTORY:\n"
    output += "-"*60 + "\n\n"
    
    for msg in session_data['messages']:
        speaker = "YOU" if msg['type'] == 'user' else "AI"
        output += f"{speaker}:\n{msg['content']}\n\n"
    
    return output

if __name__ == '__main__':
    # Create uploads directory if needed
    os.makedirs('uploads', exist_ok=True)
    
    print("\n" + "="*60)
    print("Car Fault Diagnosis AI - Web Interface")
    print("="*60)
    print("\n[OK] Server running at: http://localhost:5000")
    print("[OK] Open your browser and visit the URL above")
    print("\nPress Ctrl+C to stop the server\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
